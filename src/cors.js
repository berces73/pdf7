
import { json } from "./http.js";

export function handleOptions(request, env){
  const origin = request.headers.get("Origin") || "";
  const allowed = env.ALLOWED_ORIGIN || "*";
  const h = {
    "Access-Control-Allow-Methods": "GET,POST,PUT,PATCH,DELETE,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization, Stripe-Signature",
    "Access-Control-Max-Age": "86400",
  };
  if (allowed === "*" ) h["Access-Control-Allow-Origin"] = "*";
  else if (!origin || origin === allowed){
    h["Access-Control-Allow-Origin"] = allowed;
    h["Access-Control-Allow-Credentials"] = "true";
    h["Vary"] = "Origin";
  }
  return new Response(null, { status: 204, headers: h });
}

export function cors(env, req, headers={}){
  const allowed = env.ALLOWED_ORIGIN || "*";
  const origin = req.headers.get("Origin") || "";
  if (allowed === "*") return { ...headers, "Access-Control-Allow-Origin":"*" };
  if (!origin || origin === allowed) return { ...headers, "Access-Control-Allow-Origin": allowed, "Access-Control-Allow-Credentials":"true", "Vary":"Origin" };
  return headers;
}
