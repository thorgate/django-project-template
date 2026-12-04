import path from 'path';

import react from '@vitejs/plugin-react';
import autoprefixer from 'autoprefixer';
import { defineConfig } from 'vite';

export default defineConfig({
    // Must match Django's STATIC_URL setting
    base: '/assets/',
    plugins: [react()],
    css: {
        postcss: {
            plugins: [autoprefixer],
        },
        modules: {
            localsConvention: 'dashesOnly',
        },
        preprocessorOptions: {
            scss: {
                api: 'modern',
                loadPaths: [
                    path.resolve(__dirname, 'static', 'styles-src'),
                    path.resolve(__dirname, 'node_modules'),
                ],
            },
        },
    },
    build: {
        outDir: 'webapp/build',
        // django-vite reads the manifest to resolve hashed asset names
        manifest: true,
        rollupOptions: {
            input: {
                app: path.resolve(
                    __dirname,
                    'webapp',
                    'src',
                    'main.{% if cookiecutter.webapp_typescript == YES %}tsx{% else %}jsx{% endif %}',
                ),
                adminStyles: path.resolve(
                    __dirname,
                    'static',
                    'styles-src',
                    'admin.scss',
                ),
            },
        },
    },
    server: {
        // Listen on all interfaces so the host browser can reach the
        // dev server running inside the Docker container
        host: '0.0.0.0',
        port: 5173,
        strictPort: true,
    },
});
