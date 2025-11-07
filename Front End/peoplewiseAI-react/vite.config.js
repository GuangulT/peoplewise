import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
    plugins: [react()],
    server: {
        watch: {
            usePolling: true,
            // Use polling for file changes
            interval: 150, // Poll every second
        },
        host: true, // Allow access from other devices on the network
        port: 5173,
    }
})
