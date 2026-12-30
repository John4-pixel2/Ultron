//! Lab prototype: `audit-guard` verifies the hash-chained Ultron tool audit
//! log and redacts secret-looking values using the same rules as
//! `operator_ultron/core/tool_audit.py`.
//!
//! Read-only toward production paths unless the caller explicitly redirects
//! stdout. No network access, no third-party CLI crates.

use regex::Regex;
use serde_json::{Map, Value};
use sha2::{Digest, Sha256};
use std::env;
use std::fs::File;
use std::io::{self, BufRead, BufReader, Read, Write};
use std::process::ExitCode;
use std::sync::OnceLock;

const MAX_DEPTH: usize = 6;
const MAX_LIST: usize = 50;
const MAX_TEXT: usize = 300;

fn secret_key_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(
            r"(?i)(token|secret|password|passwd|api[_-]?key|apikey|authorization|cookie|credential|private[_-]?key)",
        )
        .expect("secret key regex")
    })
}

fn auth_text_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(
            r"(?i)((?:authorization|proxy-authorization)\s*[=:]\s*)(?:(?:bearer|basic|token)\s+)?\S+",
        )
        .expect("auth text regex")
    })
}

fn secret_text_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(
            r"(?i)((?:token|secret|password|passwd|api[_-]?key|apikey|cookie|credential)\s*[=:]\s*)(\S+)",
        )
        .expect("secret text regex")
    })
}

fn mask_text(text: &str) -> String {
    let masked = auth_text_re().replace_all(text, "${1}***");
    let masked = secret_text_re().replace_all(&masked, "${1}***");
    let char_count = masked.chars().count();
    if char_count > MAX_TEXT {
        let mut out: String = masked.chars().take(MAX_TEXT).collect();
        out.push('…');
        out.push('(');
        out.push_str(&char_count.to_string());
        out.push_str(" chars)");
        out
    } else {
        masked.into_owned()
    }
}

fn sanitize(value: &Value, depth: usize) -> Value {
    if depth > MAX_DEPTH {
        return Value::String("…".to_string());
    }
    match value {
        Value::Object(map) => {
            let mut out = Map::new();
            for (key, val) in map {
                if secret_key_re().is_match(key) {
                    out.insert(key.clone(), Value::String("***".to_string()));
                } else {
                    out.insert(key.clone(), sanitize(val, depth + 1));
                }
            }
            Value::Object(out)
        }
        Value::Array(items) => Value::Array(
            items
                .iter()
                .take(MAX_LIST)
                .map(|item| sanitize(item, depth + 1))
                .collect(),
        ),
        Value::String(text) => Value::String(mask_text(text)),
        other => other.clone(),
    }
}

/// Format an f64 the way Python's `repr(float)` / `json.dumps` does for the
/// common finite cases (shortest round-trip, Python exponent thresholds).
fn python_float(value: f64) -> String {
    if value == 0.0 {
        return if value.is_sign_negative() {
            "-0.0".to_string()
        } else {
            "0.0".to_string()
        };
    }
    let mut buf = ryu::Buffer::new();
    let raw = buf.format(value);
    let (neg, raw) = match raw.strip_prefix('-') {
        Some(rest) => (true, rest),
        None => (false, raw),
    };
    let (mantissa, exp) = match raw.find(['e', 'E']) {
        Some(pos) => {
            let exp: i32 = raw[pos + 1..].parse().unwrap_or(0);
            (&raw[..pos], exp)
        }
        None => (raw, 0),
    };
    let (int_part, frac_part) = match mantissa.find('.') {
        Some(pos) => (&mantissa[..pos], &mantissa[pos + 1..]),
        None => (mantissa, ""),
    };
    let mut digits = String::with_capacity(int_part.len() + frac_part.len());
    digits.push_str(int_part);
    digits.push_str(frac_part);
    let digits = digits.trim_start_matches('0');
    let digits = if digits.is_empty() { "0" } else { digits };
    let exp10 = exp - frac_part.len() as i32;
    let decpt = digits.len() as i32 + exp10;

    let mut out = String::new();
    if neg {
        out.push('-');
    }
    if decpt > -4 && decpt <= 16 {
        if decpt <= 0 {
            out.push_str("0.");
            for _ in 0..(-decpt) {
                out.push('0');
            }
            out.push_str(digits);
        } else if decpt as usize >= digits.len() {
            out.push_str(digits);
            for _ in 0..(decpt as usize - digits.len()) {
                out.push('0');
            }
            out.push_str(".0");
        } else {
            let split = decpt as usize;
            out.push_str(&digits[..split]);
            out.push('.');
            out.push_str(&digits[split..]);
        }
    } else {
        out.push_str(&digits[..1]);
        if digits.len() > 1 {
            out.push('.');
            out.push_str(&digits[1..]);
        }
        out.push('e');
        let exponent = decpt - 1;
        if exponent < 0 {
            out.push('-');
        } else {
            out.push('+');
        }
        let abs = exponent.unsigned_abs();
        if abs < 10 {
            out.push('0');
        }
        out.push_str(&abs.to_string());
    }
    out
}

fn escape_json_string(text: &str, out: &mut String) {
    out.push('"');
    for ch in text.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\u{0008}' => out.push_str("\\b"),
            '\u{000c}' => out.push_str("\\f"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                out.push_str(&format!("\\u{:04x}", c as u32));
            }
            c => out.push(c),
        }
    }
    out.push('"');
}

/// Canonical JSON matching Python's
/// `json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`.
fn canonical(value: &Value) -> String {
    let mut out = String::new();
    write_canonical(value, &mut out);
    out
}

fn write_canonical(value: &Value, out: &mut String) {
    match value {
        Value::Null => out.push_str("null"),
        Value::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
        Value::Number(num) => {
            if let Some(i) = num.as_i64() {
                out.push_str(&i.to_string());
            } else if let Some(u) = num.as_u64() {
                out.push_str(&u.to_string());
            } else if let Some(f) = num.as_f64() {
                out.push_str(&python_float(f));
            } else {
                out.push_str(&num.to_string());
            }
        }
        Value::String(text) => escape_json_string(text, out),
        Value::Array(items) => {
            out.push('[');
            for (idx, item) in items.iter().enumerate() {
                if idx > 0 {
                    out.push(',');
                }
                write_canonical(item, out);
            }
            out.push(']');
        }
        Value::Object(map) => {
            let mut keys: Vec<&String> = map.keys().collect();
            keys.sort();
            out.push('{');
            for (idx, key) in keys.into_iter().enumerate() {
                if idx > 0 {
                    out.push(',');
                }
                escape_json_string(key, out);
                out.push(':');
                write_canonical(&map[key], out);
            }
            out.push('}');
        }
    }
}

fn sha256_hex(data: &str) -> String {
    let mut hasher = Sha256::new();
    hasher.update(data.as_bytes());
    let digest = hasher.finalize();
    let mut out = String::with_capacity(digest.len() * 2);
    for byte in digest {
        use std::fmt::Write as _;
        let _ = write!(out, "{byte:02x}");
    }
    out
}

fn entry_hash(prev: &str, body: &Value) -> String {
    let mut data = String::with_capacity(prev.len() + 1 + 512);
    data.push_str(prev);
    data.push(':');
    data.push_str(&canonical(body));
    sha256_hex(&data)
}

struct VerifyOutcome {
    ok: bool,
    message: String,
    entries: u64,
}

fn verify_lines<R: BufRead>(mut reader: R) -> VerifyOutcome {
    let mut prev = String::new();
    let mut expected_seq: u64 = 1;
    let mut count: u64 = 0;
    let mut line = String::new();
    let mut lineno: u64 = 0;
    loop {
        line.clear();
        match reader.read_line(&mut line) {
            Ok(0) => break,
            Ok(_) => {
                lineno += 1;
                let trimmed = line.trim();
                if trimmed.is_empty() {
                    continue;
                }
                let value: Value = match serde_json::from_str(trimmed) {
                    Ok(v) => v,
                    Err(_) => {
                        return VerifyOutcome {
                            ok: false,
                            message: format!("line {lineno}: invalid JSON"),
                            entries: count,
                        }
                    }
                };
                let Value::Object(mut map) = value else {
                    return VerifyOutcome {
                        ok: false,
                        message: format!("line {lineno}: entry is not an object"),
                        entries: count,
                    };
                };
                let seq = map.get("seq").and_then(Value::as_u64);
                if seq != Some(expected_seq) {
                    let shown = match map.get("seq") {
                        Some(v) => v.to_string(),
                        None => "None".to_string(),
                    };
                    return VerifyOutcome {
                        ok: false,
                        message: format!(
                            "line {lineno}: expected seq {expected_seq}, got {shown}"
                        ),
                        entries: count,
                    };
                }
                let actual_prev = match map.get("prev_hash") {
                    None => Some(""),
                    Some(Value::String(text)) => Some(text.as_str()),
                    Some(_) => None,
                };
                if actual_prev != Some(prev.as_str()) {
                    return VerifyOutcome {
                        ok: false,
                        message: format!("line {lineno}: prev_hash does not match previous entry"),
                        entries: count,
                    };
                }
                let given = map
                    .get("hash")
                    .and_then(Value::as_str)
                    .unwrap_or("")
                    .to_string();
                map.remove("hash");
                let body = Value::Object(map);
                if given != entry_hash(&prev, &body) {
                    return VerifyOutcome {
                        ok: false,
                        message: format!("line {lineno}: hash mismatch"),
                        entries: count,
                    };
                }
                prev = given;
                expected_seq += 1;
                count += 1;
            }
            Err(err) => {
                return VerifyOutcome {
                    ok: false,
                    message: format!("read failed: {err}"),
                    entries: count,
                }
            }
        }
    }
    let message = if count == 0 {
        "no entries".to_string()
    } else {
        format!("{count} entries verified")
    };
    VerifyOutcome {
        ok: true,
        message,
        entries: count,
    }
}

fn read_all(path: Option<&str>) -> io::Result<String> {
    match path {
        Some(p) => std::fs::read_to_string(p),
        None => {
            let mut buf = String::new();
            io::stdin().read_to_string(&mut buf)?;
            Ok(buf)
        }
    }
}

fn cmd_verify(args: &[String]) -> ExitCode {
    let path = args.iter().find(|a| !a.starts_with('-')).map(String::as_str);
    let outcome = match path {
        Some(p) if !std::path::Path::new(p).exists() => VerifyOutcome {
            ok: true,
            message: "no entries".to_string(),
            entries: 0,
        },
        Some(p) => match File::open(p) {
            Ok(file) => verify_lines(BufReader::new(file)),
            Err(err) => VerifyOutcome {
                ok: false,
                message: format!("read failed: {err}"),
                entries: 0,
            },
        },
        None => verify_lines(BufReader::new(io::stdin())),
    };
    let mut out = String::new();
    out.push_str("{\"ok\":");
    out.push_str(if outcome.ok { "true" } else { "false" });
    out.push_str(",\"entries\":");
    out.push_str(&outcome.entries.to_string());
    out.push_str(",\"message\":");
    escape_json_string(&outcome.message, &mut out);
    out.push('}');
    println!("{out}");
    if outcome.ok {
        ExitCode::SUCCESS
    } else {
        ExitCode::from(1)
    }
}

fn cmd_redact(args: &[String]) -> ExitCode {
    let lines_mode = args.iter().any(|a| a == "--lines");
    let path = args
        .iter()
        .find(|a| !a.starts_with('-'))
        .map(String::as_str);
    let input = match read_all(path) {
        Ok(text) => text,
        Err(err) => {
            eprintln!("{{\"ok\":false,\"error\":\"read failed: {}\"}}", err);
            return ExitCode::from(2);
        }
    };
    let stdout = io::stdout();
    let mut writer = io::BufWriter::new(stdout.lock());
    if lines_mode {
        for (idx, line) in input.lines().enumerate() {
            let trimmed = line.trim();
            if trimmed.is_empty() {
                continue;
            }
            let value: Value = match serde_json::from_str(trimmed) {
                Ok(v) => v,
                Err(_) => {
                    eprintln!(
                        "{{\"ok\":false,\"error\":\"line {}: invalid JSON\"}}",
                        idx + 1
                    );
                    return ExitCode::from(2);
                }
            };
            let clean = sanitize(&value, 0);
            let _ = writeln!(writer, "{}", canonical(&clean));
        }
    } else {
        let value: Value = match serde_json::from_str(&input) {
            Ok(v) => v,
            Err(_) => {
                eprintln!("{{\"ok\":false,\"error\":\"invalid JSON\"}}");
                return ExitCode::from(2);
            }
        };
        let clean = sanitize(&value, 0);
        let _ = writeln!(writer, "{}", canonical(&clean));
    }
    let _ = writer.flush();
    ExitCode::SUCCESS
}

fn usage() -> ExitCode {
    eprintln!(
        "usage:\n  audit-guard verify [PATH]\n  audit-guard redact [--lines] [PATH]\n\
         Reads stdin when PATH is omitted."
    );
    ExitCode::from(2)
}

fn main() -> ExitCode {
    let args: Vec<String> = env::args().skip(1).collect();
    let Some(cmd) = args.first().map(String::as_str) else {
        return usage();
    };
    match cmd {
        "verify" => cmd_verify(&args[1..]),
        "redact" => cmd_redact(&args[1..]),
        _ => usage(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn canonical_matches_python_float_cases() {
        let cases: &[(f64, &str)] = &[
            (1.0, "1.0"),
            (0.0, "0.0"),
            (-0.0, "-0.0"),
            (2317.087, "2317.087"),
            (0.0001, "0.0001"),
            (0.00001, "1e-05"),
            (1e15, "1000000000000000.0"),
            (1e16, "1e+16"),
            (1.5e-7, "1.5e-07"),
            (1234567890.125, "1234567890.125"),
        ];
        for (value, expected) in cases {
            assert_eq!(python_float(*value), *expected, "value={value}");
        }
    }

    #[test]
    fn redacts_secrets_and_limits_like_python() {
        let input = r#"{"api_key":"sk-super-secret","nested":{"password":"hunter2"},"command":"curl -H 'Authorization: Bearer abc123' --token=xyz secret=foo","question":"How does it work?"}"#;
        let value: Value = serde_json::from_str(input).unwrap();
        let clean = sanitize(&value, 0);
        let dumped = canonical(&clean);
        for secret in ["sk-super-secret", "hunter2", "abc123", "xyz", "foo"] {
            assert!(!dumped.contains(secret), "leaked {secret}");
        }
        assert_eq!(clean["api_key"], "***");
        assert_eq!(clean["question"], "How does it work?");
    }

    #[test]
    fn truncates_long_text_and_deep_values() {
        let long = Value::String("x".repeat(305));
        assert_eq!(
            sanitize(&long, 0),
            Value::String(format!("{}…(305 chars)", "x".repeat(300)))
        );
        let mut cur = Value::String("leaf".to_string());
        for _ in 0..8 {
            cur = Value::Object(Map::from_iter([("k".to_string(), cur)]));
        }
        let rendered = canonical(&sanitize(&cur, 0));
        assert!(rendered.contains("\"…\""));
        let arr = Value::Array((0..60).map(|i| Value::from(i)).collect());
        assert_eq!(sanitize(&arr, 0).as_array().unwrap().len(), 50);
    }

    #[test]
    fn verifies_and_detects_tampering() {
        let first_body = serde_json::json!({"seq":1,"ts":"2026-01-01T00:00:00.000+00:00","receipt":"abc","kind":"action","tool":"t","status":"ok","duration_ms":1.0,"params":{},"params_sha256":"p","result_sha256":"","result_chars":0,"prev_hash":""});
        let first_hash = entry_hash("", &first_body);
        let mut first = first_body.as_object().unwrap().clone();
        first.insert("hash".to_string(), Value::String(first_hash.clone()));
        let line1 = canonical(&Value::Object(first));
        let good = format!("{line1}\n");
        let outcome = verify_lines(good.as_bytes());
        assert!(outcome.ok, "{}", outcome.message);
        assert_eq!(outcome.entries, 1);

        let tampered = good.replace("\"params\":{}", "\"params\":{\"x\":1}");
        let outcome = verify_lines(tampered.as_bytes());
        assert!(!outcome.ok);
        assert_eq!(outcome.message, "line 1: hash mismatch");
    }
}
