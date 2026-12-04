import path from 'path';

import react from '@vitejs/plugin-react';
import autoprefixer from 'autoprefixer';
import { defineConfig } from 'vitest/config';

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
    test: {
        globals: true,
        environment: 'jsdom',
        setupFiles: [
            '@testing-library/jest-dom/vitest',
            './webapp/src/test-setup.{% if cookiecutter.webapp_typescript == YES %}ts{% else %}js{% endif %}',
        ],
        include: ['webapp/src/**/*.{test,spec}.{js,jsx,ts,tsx}'],
        reporters: ['default', ['junit', { outputFile: 'coverage/junit.xml' }]],
        coverage: {
            provider: 'v8',
            reportsDirectory: 'coverage',
            reporter: ['json', 'lcov', 'text', 'clover', 'cobertura'],
            include: ['webapp/src/**/*.{js,jsx,ts,tsx}'],
            exclude: [
                'webapp/src/main.{js,jsx,ts,tsx}',
                'webapp/src/test-setup.{js,ts}',
                'webapp/src/test-utils.{js,jsx,ts,tsx}',
                'webapp/src/**/*.stories.{js,jsx,ts,tsx}',
                'webapp/src/.storybook/**',
            ],
        },
    },
});
