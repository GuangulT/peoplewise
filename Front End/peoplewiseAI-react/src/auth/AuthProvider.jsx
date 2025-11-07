// src/auth/AuthProvider.jsx
import React from "react";
import { AuthProvider as BaseAuthProvider } from "./AuthContext.jsx";

// Keep both default and named export for compatibility
export default function AuthProvider(props) {
    return <BaseAuthProvider {...props} />;
}
export { BaseAuthProvider as AuthProvider };
