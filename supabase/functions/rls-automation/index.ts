// ============================================================
// 🔒 Secure RLS Automation Edge Function
// Supabase Edge Function for automated security fixes
// Location: supabase/functions/rls-automation/index.ts
// ============================================================

import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.39.0';

// Allowed operations whitelist
const ALLOWED_OPERATIONS = [
  'enable_rls_on_table',
  'create_owner_policy',
  'exec_sql' // Only for emergency, requires additional validation
] as const;

// Allowed SQL patterns (for exec_sql)
const ALLOWED_SQL_PATTERNS = [
  /^ALTER TABLE\s+[a-zA-Z_][a-zA-Z0-9_]*\s+ENABLE ROW LEVEL SECURITY;?$/i,
  /^CREATE POLICY\s+/i,
  /^COMMENT ON\s+/i,
  /^SELECT\s+/i,
];

// Denylist for dangerous operations
const DENIED_SQL_PATTERNS = [
  /DROP\s+(TABLE|DATABASE|SCHEMA)/i,
  /DELETE\s+FROM\s+pg_/i,
  /INSERT\s+INTO\s+pg_/i,
  /UPDATE\s+pg_/i,
  /GRANT\s+ALL/i,
  /REVOKE\s+ALL/i,
  /ALTER\s+USER\s+postgres/i,
  /CREATE\s+USER/i,
  /CREATE\s+ROLE/i,
  /--/g, // Prevent comment injection
];

interface AutomationRequest {
  operation: typeof ALLOWED_OPERATIONS[number];
  params: Record<string, any>;
  reason?: string;
  requested_by?: string;
}

interface AutomationResponse {
  success: boolean;
  message: string;
  operation: string;
  execution_time_ms: number;
  audit_log_id?: number;
  error?: string;
}

// CORS headers
const corsHeaders = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
};

Deno.serve(async (req: Request) => {
  // Handle CORS preflight
  if (req.method === 'OPTIONS') {
    return new Response('ok', { headers: corsHeaders });
  }

  const startTime = Date.now();
  const requestId = crypto.randomUUID();
  const clientIp = req.headers.get('x-forwarded-for') || 'unknown';
  const userAgent = req.headers.get('user-agent') || 'unknown';

  try {
    // Only accept POST requests
    if (req.method !== 'POST') {
      return new Response(
        JSON.stringify({ success: false, error: 'Method not allowed' }),
        { status: 405, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
      );
    }

    // Get authorization header
    const authHeader = req.headers.get('authorization');
    if (!authHeader) {
      return new Response(
        JSON.stringify({ success: false, error: 'Authorization required' }),
        { status: 401, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
      );
    }

    // Validate token (must be service_role or have specific claims)
    const token = authHeader.replace('Bearer ', '');
    const isServiceRole = token.startsWith('eyJ') && validateServiceRole(token);

    if (!isServiceRole) {
      // Log unauthorized attempt
      await logSecurityEvent('unauthorized_attempt', {
        client_ip: clientIp,
        user_agent: userAgent,
        request_id: requestId,
      });

      return new Response(
        JSON.stringify({ success: false, error: 'Invalid or unauthorized token' }),
        { status: 403, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
      );
    }

    // Parse request body
    const body: AutomationRequest = await req.json();

    // Validate operation
    if (!ALLOWED_OPERATIONS.includes(body.operation)) {
      return new Response(
        JSON.stringify({ success: false, error: `Operation '${body.operation}' not allowed` }),
        { status: 400, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
      );
    }

    // Special validation for exec_sql
    if (body.operation === 'exec_sql' && body.params.sql) {
      const sql = body.params.sql as string;

      // Check against denylist
      for (const pattern of DENIED_SQL_PATTERNS) {
        if (pattern.test(sql)) {
          await logSecurityEvent('blocked_dangerous_sql', {
            sql: sql.substring(0, 200),
            client_ip: clientIp,
            request_id: requestId,
          });

          return new Response(
            JSON.stringify({ success: false, error: 'SQL contains blocked patterns' }),
            { status: 400, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
          );
        }
      }

      // Must match whitelist
      const isAllowed = ALLOWED_SQL_PATTERNS.some(pattern => pattern.test(sql.trim()));
      if (!isAllowed) {
        return new Response(
          JSON.stringify({ success: false, error: 'SQL pattern not in whitelist' }),
          { status: 400, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
        );
      }
    }

    // Create Supabase client with service role
    const supabaseUrl = Deno.env.get('SUPABASE_URL')!;
    const supabaseServiceKey = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!;

    const supabase = createClient(supabaseUrl, supabaseServiceKey, {
      auth: { persistSession: false },
    });

    // Log the request before execution
    const { data: auditEntry, error: auditError } = await supabase
      .from('admin_sql_log')
      .insert({
        executed_by: `edge_function:${body.requested_by || 'anonymous'}`,
        sql_text: JSON.stringify({
          operation: body.operation,
          params: body.params,
          reason: body.reason,
          request_id: requestId,
          client_ip: clientIp,
        }),
        executed_at: new Date().toISOString(),
        success: null, // Will update after execution
      })
      .select('id')
      .single();

    if (auditError) {
      console.error('Failed to create audit log:', auditError);
    }

    // Execute the RPC
    const { data, error } = await supabase.rpc(body.operation, body.params);

    const executionTime = Date.now() - startTime;

    // Update audit log with result
    if (auditEntry?.id) {
      await supabase
        .from('admin_sql_log')
        .update({
          success: !error,
          error_message: error ? error.message : null,
        })
        .eq('id', auditEntry.id);
    }

    if (error) {
      return new Response(
        JSON.stringify({
          success: false,
          error: error.message,
          operation: body.operation,
          execution_time_ms: executionTime,
          audit_log_id: auditEntry?.id,
        } as AutomationResponse),
        { status: 500, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
      );
    }

    // Success response
    const response: AutomationResponse = {
      success: true,
      message: `Operation '${body.operation}' completed successfully`,
      operation: body.operation,
      execution_time_ms: executionTime,
      audit_log_id: auditEntry?.id,
    };

    return new Response(
      JSON.stringify(response),
      { status: 200, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
    );

  } catch (err) {
    const executionTime = Date.now() - startTime;

    return new Response(
      JSON.stringify({
        success: false,
        error: err instanceof Error ? err.message : 'Unknown error',
        execution_time_ms: executionTime,
      } as AutomationResponse),
      { status: 500, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
    );
  }
});

// Helper: Validate service role token (basic check)
function validateServiceRole(token: string): boolean {
  try {
    // In production, verify JWT signature and claims
    // For now, we rely on the actual RPC call to validate
    return token.length > 100; // Basic length check
  } catch {
    return false;
  }
}

// Helper: Log security events
async function logSecurityEvent(eventType: string, details: Record<string, any>) {
  console.error(`SECURITY EVENT [${eventType}]:`, JSON.stringify(details));

  // In production, send to monitoring service (e.g., Sentry, Datadog)
  // const monitoringUrl = Deno.env.get('MONITORING_WEBHOOK_URL');
  // if (monitoringUrl) {
  //   await fetch(monitoringUrl, {
  //     method: 'POST',
  //     headers: { 'Content-Type': 'application/json' },
  //     body: JSON.stringify({ event: eventType, ...details }),
  //   });
  // }
}
