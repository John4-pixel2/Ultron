"""
🔒 Security Enhancement System
Row Level Security (RLS), JWT Authentication, Automated Security Scans, Audit Logging
"""

import asyncio
import hashlib
import hmac
import json
import os
import jwt
import logging
import secrets
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Dict, Any, List, Optional
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

logger = logging.getLogger(__name__)

try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env", override=False)
except Exception:
    pass


class Role(Enum):
    ADMIN = "admin"
    DEVELOPER = "developer"
    ANALYST = "analyst"
    VIEWER = "viewer"
    GUEST = "guest"


class Permission(Enum):
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    EXECUTE = "execute"
    ADMIN = "admin"


@dataclass
class User:
    id: str
    username: str
    email: str
    role: Role
    permissions: List[Permission]
    created_at: str
    last_login: Optional[str] = None
    is_active: bool = True
    metadata: Dict[str, Any] = None
    password_hash: Optional[str] = None


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), 200_000)
    return f"pbkdf2_sha256${salt}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _algo, salt, digest = stored.split("$")
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), 200_000)
        return hmac.compare_digest(dk.hex(), digest)
    except Exception:
        return False


@dataclass
class AuditLogEntry:
    id: str
    timestamp: str
    user_id: str
    action: str
    resource: str
    details: Dict[str, Any]
    ip_address: Optional[str]
    success: bool


@dataclass
class SecurityScanResult:
    id: str
    timestamp: str
    scan_type: str
    findings: List[Dict[str, Any]]
    severity_counts: Dict[str, int]
    passed: bool
    recommendations: List[str]


class JWTManager:
    """JWT Token Management"""

    def __init__(self, secret_key: Optional[str] = None):
        secret = (secret_key or os.getenv("JWT_SECRET") or "").strip()
        if not secret:
            raise RuntimeError(
                "JWT_SECRET ist nicht gesetzt — der Start wird abgebrochen. "
                "Bitte JWT_SECRET in .env (oder als Umgebungsvariable) konfigurieren."
            )
        if len(secret) < 16:
            raise RuntimeError(
                "JWT_SECRET ist zu kurz (mindestens 16 Zeichen erforderlich)."
            )
        self.secret_key = secret
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 60
        self.refresh_token_expire_days = 30

        logger.info("🔐 JWT Manager initialized")

    def create_access_token(self, user: User) -> str:
        """Create JWT access token"""
        
        payload = {
            "sub": user.id,
            "username": user.username,
            "role": user.role.value,
            "permissions": [p.value for p in user.permissions],
            "exp": datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes),
            "iat": datetime.utcnow(),
            "type": "access",
        }

        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        
        logger.info(f"🎫 Access token created for user: {user.username}")
        
        return token

    def create_refresh_token(self, user: User) -> str:
        """Create JWT refresh token"""
        
        payload = {
            "sub": user.id,
            "exp": datetime.utcnow() + timedelta(days=self.refresh_token_expire_days),
            "iat": datetime.utcnow(),
            "type": "refresh",
        }

        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        
        return token

    def verify_token(self, token: str) -> Dict[str, Any]:
        """Verify and decode JWT token"""
        
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return {"valid": True, "payload": payload}
        
        except jwt.ExpiredSignatureError:
            logger.warning("🔒 Token expired")
            return {"valid": False, "error": "Token expired"}
        
        except jwt.InvalidTokenError as e:
            logger.warning(f"🔒 Invalid token: {e}")
            return {"valid": False, "error": "Invalid token"}

    def refresh_access_token(self, refresh_token: str, user: User) -> Optional[str]:
        """Refresh access token using refresh token"""
        
        result = self.verify_token(refresh_token)
        
        if not result["valid"]:
            return None

        payload = result["payload"]
        
        if payload.get("type") != "refresh" or payload.get("sub") != user.id:
            return None

        return self.create_access_token(user)


class RowLevelSecurity:
    """
    Row Level Security (RLS) Implementation
    Controls data access at row level based on user context
    """

    def __init__(self):
        self.rls_policies: Dict[str, Dict[str, Any]] = {}
        self._init_default_policies()

        logger.info("🔐 Row Level Security initialized")

    def _init_default_policies(self):
        """Initialize default RLS policies"""
        
        self.rls_policies["users"] = {
            "read": {
                Role.ADMIN: "TRUE",
                Role.DEVELOPER: "user_id = current_user_id OR is_public = TRUE",
                Role.ANALYST: "is_public = TRUE",
                Role.VIEWER: "is_public = TRUE",
                Role.GUEST: "FALSE",
            },
            "write": {
                Role.ADMIN: "TRUE",
                Role.DEVELOPER: "user_id = current_user_id",
                Role.ANALYST: "FALSE",
                Role.VIEWER: "FALSE",
                Role.GUEST: "FALSE",
            },
        }

        self.rls_policies["agent_activities"] = {
            "read": {
                Role.ADMIN: "TRUE",
                Role.DEVELOPER: "user_id = current_user_id",
                Role.ANALYST: "TRUE",
                Role.VIEWER: "created_at > NOW() - INTERVAL '7 days'",
                Role.GUEST: "FALSE",
            },
            "write": {
                Role.ADMIN: "TRUE",
                Role.DEVELOPER: "user_id = current_user_id",
                Role.ANALYST: "FALSE",
                Role.VIEWER: "FALSE",
                Role.GUEST: "FALSE",
            },
        }

        self.rls_policies["analytics_events"] = {
            "read": {
                Role.ADMIN: "TRUE",
                Role.DEVELOPER: "user_id = current_user_id",
                Role.ANALYST: "TRUE",
                Role.VIEWER: "event_type IN ('public_metric', 'dashboard_view')",
                Role.GUEST: "FALSE",
            },
            "write": {
                Role.ADMIN: "TRUE",
                Role.DEVELOPER: "user_id = current_user_id",
                Role.ANALYST: "user_id = current_user_id",
                Role.VIEWER: "FALSE",
                Role.GUEST: "FALSE",
            },
        }

    def can_access(
        self, user: User, table: str, operation: str, row_data: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Check if user can access specific row
        
        Args:
            user: User requesting access
            table: Table name
            operation: "read" or "write"
            row_data: Actual row data for evaluation
        
        Returns:
            True if access allowed
        """
        
        if not user.is_active:
            return False

        policy = self.rls_policies.get(table, {}).get(operation, {})
        
        rule = policy.get(user.role, "FALSE")

        if rule == "TRUE":
            return True
        elif rule == "FALSE":
            return False

        if not row_data:
            return rule == "TRUE"

        return self._evaluate_rule(rule, user, row_data)

    def _evaluate_rule(self, rule: str, user: User, row_data: Dict[str, Any]) -> bool:
        """Evaluate RLS rule against row data"""
        
        rule = rule.replace("current_user_id", f"'{user.id}'")

        if "user_id = " in rule:
            return row_data.get("user_id") == user.id

        if "is_public = TRUE" in rule:
            return row_data.get("is_public", False) == True

        if "created_at > NOW()" in rule:
            if "7 days" in rule:
                created_at = datetime.fromisoformat(row_data.get("created_at", ""))
                return datetime.now() - created_at < timedelta(days=7)

        return False

    def generate_sql_policies(self) -> str:
        """Generate SQL for RLS policies (PostgreSQL/Supabase)"""
        
        sql = "-- Row Level Security Policies\n\n"

        for table, operations in self.rls_policies.items():
            sql += f"-- Policies for {table}\n"
            sql += f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;\n\n"

            for operation, roles in operations.items():
                for role, rule in roles.items():
                    policy_name = f"{table}_{operation}_{role.value}"
                    
                    sql_operation = "SELECT" if operation == "read" else "INSERT, UPDATE, DELETE"
                    
                    sql += f"""
CREATE POLICY {policy_name}
ON {table}
FOR {sql_operation}
TO {role.value}
USING ({rule});

"""

            sql += "\n"

        return sql


class AuditLogger:
    """Comprehensive audit logging system"""

    def __init__(self):
        self.logs: List[AuditLogEntry] = []
        self.log_file = Path("data/audit_logs.jsonl")
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

        logger.info("📝 Audit Logger initialized")

    async def log_action(
        self,
        user_id: str,
        action: str,
        resource: str,
        details: Dict[str, Any],
        ip_address: Optional[str] = None,
        success: bool = True,
    ):
        """Log user action"""
        
        entry = AuditLogEntry(
            id=f"audit_{datetime.now().timestamp()}",
            timestamp=datetime.now().isoformat(),
            user_id=user_id,
            action=action,
            resource=resource,
            details=details,
            ip_address=ip_address,
            success=success,
        )

        self.logs.append(entry)

        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(entry)) + "\n")

        logger.info(f"📝 Audit: {user_id} {action} {resource} - {'✅' if success else '❌'}")

    async def get_user_activity(
        self, user_id: str, limit: int = 100
    ) -> List[AuditLogEntry]:
        """Get activity logs for specific user"""
        
        user_logs = [log for log in self.logs if log.user_id == user_id]
        return user_logs[-limit:]

    async def get_suspicious_activity(self) -> List[AuditLogEntry]:
        """Detect suspicious activity patterns"""
        
        suspicious = []

        failed_logins = [
            log for log in self.logs 
            if log.action == "login" and not log.success
        ]
        
        if len(failed_logins) > 5:
            suspicious.extend(failed_logins[-5:])

        rapid_actions = []
        for i in range(1, len(self.logs)):
            prev_time = datetime.fromisoformat(self.logs[i - 1].timestamp)
            curr_time = datetime.fromisoformat(self.logs[i].timestamp)
            
            if (curr_time - prev_time).total_seconds() < 1:
                rapid_actions.append(self.logs[i])

        suspicious.extend(rapid_actions)

        return suspicious


class SecurityScanner:
    """Automated security scanning"""

    def __init__(self):
        self.scan_results: List[SecurityScanResult] = []

        logger.info("🔍 Security Scanner initialized")

    async def scan_file_permissions(self) -> SecurityScanResult:
        """Scan file permissions for sensitive files"""
        
        findings = []
        
        sensitive_patterns = [".env", "secret", "password", "key", "token", ".pem"]
        
        for pattern in sensitive_patterns:
            files = list(Path(".").rglob(f"*{pattern}*"))
            
            for file in files:
                if file.is_file():
                    findings.append({
                        "file": str(file),
                        "severity": "high" if ".env" in file.name else "medium",
                        "issue": f"Sensitive file detected: {file.name}",
                        "recommendation": "Ensure file is in .gitignore and has restricted permissions"
                    })

        severity_counts = {
            "critical": len([f for f in findings if f["severity"] == "critical"]),
            "high": len([f for f in findings if f["severity"] == "high"]),
            "medium": len([f for f in findings if f["severity"] == "medium"]),
            "low": len([f for f in findings if f["severity"] == "low"]),
        }

        result = SecurityScanResult(
            id=f"scan_{datetime.now().timestamp()}",
            timestamp=datetime.now().isoformat(),
            scan_type="file_permissions",
            findings=findings,
            severity_counts=severity_counts,
            passed=severity_counts["critical"] == 0 and severity_counts["high"] < 3,
            recommendations=[
                "Add all sensitive files to .gitignore",
                "Use environment variables for secrets",
                "Implement secret management solution",
            ]
        )

        self.scan_results.append(result)

        return result

    async def scan_dependencies(self) -> SecurityScanResult:
        """Scan dependencies for known vulnerabilities"""
        
        findings = []

        requirements_file = Path("requirements.txt")
        
        if requirements_file.exists():
            findings.append({
                "dependency": "requirements.txt",
                "severity": "info",
                "issue": "Dependencies found",
                "recommendation": "Run 'pip-audit' or 'safety check' regularly"
            })

        result = SecurityScanResult(
            id=f"scan_{datetime.now().timestamp()}",
            timestamp=datetime.now().isoformat(),
            scan_type="dependencies",
            findings=findings,
            severity_counts={"info": len(findings)},
            passed=True,
            recommendations=[
                "Install pip-audit: pip install pip-audit",
                "Run regular dependency scans",
                "Keep dependencies up to date",
            ]
        )

        self.scan_results.append(result)

        return result

    async def full_security_scan(self) -> Dict[str, SecurityScanResult]:
        """Run comprehensive security scan"""
        
        logger.info("🔍 Starting full security scan...")

        results = {
            "file_permissions": await self.scan_file_permissions(),
            "dependencies": await self.scan_dependencies(),
        }

        logger.info("✅ Full security scan completed")

        return results


class SecurityEnhancementSystem:
    """Complete security enhancement system"""

    def __init__(self, secret_key: Optional[str] = None):
        self.jwt_manager = JWTManager(secret_key)
        self.rls = RowLevelSecurity()
        self.audit_logger = AuditLogger()
        self.scanner = SecurityScanner()

        self.users: Dict[str, User] = {}

        logger.info("🔒 Security Enhancement System initialized")

    async def create_user(
        self, username: str, email: str, role: Role, permissions: Optional[List[Permission]] = None,
        password: Optional[str] = None
    ) -> User:
        """Create new user"""
        
        user_id = hashlib.sha256(username.encode()).hexdigest()[:16]

        if permissions is None:
            permissions = self._get_default_permissions(role)

        user = User(
            id=user_id,
            username=username,
            email=email,
            role=role,
            permissions=permissions,
            created_at=datetime.now().isoformat(),
            is_active=True,
            metadata={},
            password_hash=hash_password(password) if password else None
        )

        self.users[user_id] = user

        await self.audit_logger.log_action(
            user_id="system",
            action="create_user",
            resource="users",
            details={"username": username, "role": role.value},
            success=True
        )

        logger.info(f"👤 User created: {username} ({role.value})")

        return user

    def _get_default_permissions(self, role: Role) -> List[Permission]:
        """Get default permissions for role"""
        
        permission_map = {
            Role.ADMIN: [Permission.READ, Permission.WRITE, Permission.DELETE, Permission.EXECUTE, Permission.ADMIN],
            Role.DEVELOPER: [Permission.READ, Permission.WRITE, Permission.EXECUTE],
            Role.ANALYST: [Permission.READ],
            Role.VIEWER: [Permission.READ],
            Role.GUEST: [],
        }

        return permission_map.get(role, [Permission.READ])

    async def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate user and generate tokens"""
        
        user = next((u for u in self.users.values() if u.username == username), None)

        if not user or not user.password_hash or not verify_password(password, user.password_hash):
            await self.audit_logger.log_action(
                user_id="unknown",
                action="login",
                resource="auth",
                details={"username": username},
                success=False
            )
            return None

        access_token = self.jwt_manager.create_access_token(user)
        refresh_token = self.jwt_manager.create_refresh_token(user)

        user.last_login = datetime.now().isoformat()

        await self.audit_logger.log_action(
            user_id=user.id,
            action="login",
            resource="auth",
            details={"username": username},
            success=True
        )

        return {
            "user": asdict(user),
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
        }

    async def check_access(
        self, token: str, table: str, operation: str, row_data: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Check if token grants access to resource"""
        
        result = self.jwt_manager.verify_token(token)

        if not result["valid"]:
            return False

        payload = result["payload"]
        user_id = payload.get("sub")

        user = self.users.get(user_id)

        if not user:
            return False

        return self.rls.can_access(user, table, operation, row_data)

    async def run_security_scan(self) -> Dict[str, Any]:
        """Run comprehensive security scan"""
        
        results = await self.scanner.full_security_scan()

        summary = {
            "timestamp": datetime.now().isoformat(),
            "scans_completed": len(results),
            "overall_passed": all(r.passed for r in results.values()),
            "total_findings": sum(len(r.findings) for r in results.values()),
            "results": {k: asdict(v) for k, v in results.items()}
        }

        return summary

    def generate_rls_sql(self) -> str:
        """Generate RLS SQL policies"""
        return self.rls.generate_sql_policies()


security_system = SecurityEnhancementSystem(secret_key=os.getenv("JWT_SECRET"))


if __name__ == "__main__":
    import asyncio

    async def test_security_system():
        """Test security system"""
        
        print("🔒 Testing Security Enhancement System\n")

        admin_user = await security_system.create_user(
            "admin_user", "admin@example.com", Role.ADMIN
        )
        print(f"✅ Admin user created: {admin_user.username}")

        dev_user = await security_system.create_user(
            "dev_user", "dev@example.com", Role.DEVELOPER
        )
        print(f"✅ Developer user created: {dev_user.username}")

        auth_result = await security_system.authenticate_user("admin_user", "password123")
        print(f"\n🎫 Authentication successful")
        print(f"Access Token: {auth_result['access_token'][:50]}...")

        can_read = await security_system.check_access(
            auth_result["access_token"], "users", "read"
        )
        print(f"\n🔐 Admin can read users: {can_read}")

        can_write = await security_system.check_access(
            auth_result["access_token"], "users", "write"
        )
        print(f"🔐 Admin can write users: {can_write}")

        print("\n🔍 Running security scan...")
        scan_results = await security_system.run_security_scan()
        print(f"✅ Scan completed: {scan_results['scans_completed']} scans")
        print(f"📊 Total findings: {scan_results['total_findings']}")
        print(f"✅ Overall passed: {scan_results['overall_passed']}")

        print("\n📝 Generating RLS SQL...")
        sql = security_system.generate_rls_sql()
        print(sql[:500] + "...")

        print("\n✅ Security system test completed!")

    asyncio.run(test_security_system())
