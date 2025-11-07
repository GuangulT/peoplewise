// src/auth/useHasRole.js
import useAuth from "../auth/useAuth.js";

/**
 * Accepts either:
 *   useHasRole('hr','admin')
 * or
 *   useHasRole(['hr','admin'])
 */
export default function useHasRole(...allowed) {
    const { user } = useAuth();
    const wanted = allowed.flatMap(a => Array.isArray(a) ? a : [a]).filter(Boolean);
    if (!user || !Array.isArray(user.roles)) return false;
    return wanted.some(r => user.roles.includes(r));
}
