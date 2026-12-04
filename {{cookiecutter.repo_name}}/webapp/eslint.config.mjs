import js from '@eslint/js';
import eslintConfigPrettier from 'eslint-config-prettier';
import jsxA11y from 'eslint-plugin-jsx-a11y';
import react from 'eslint-plugin-react';
import reactHooks from 'eslint-plugin-react-hooks';
import globals from 'globals';
{%- if cookiecutter.webapp_typescript == YES %}
import tseslint from 'typescript-eslint';
{%- endif %}

export default [
    {
        ignores: [
            'node_modules/**',
            'webapp/build/**',
            'storybook-static/**',
            'coverage/**',
            '**/__snapshots__/**',
        ],
    },
    js.configs.recommended,
{%- if cookiecutter.webapp_typescript == YES %}
    ...tseslint.configs.recommended,
{%- endif %}
    react.configs.flat.recommended,
    jsxA11y.flatConfigs.recommended,
    {
        plugins: {
            'react-hooks': reactHooks,
        },
        rules: {
            'react-hooks/rules-of-hooks': 'error',
            'react-hooks/exhaustive-deps': 'warn',
        },
    },
    {
        languageOptions: {
            globals: {
                ...globals.browser,
                // Provided by the Django page / JavaScriptCatalog
                DJ_CONST: 'readonly',
                django: 'readonly',
                // Provided by the bundler (process.env define, webpack HMR)
                process: 'readonly',
                module: 'readonly',
            },
        },
        linterOptions: {
            reportUnusedDisableDirectives: 'off',
        },
        settings: {
            react: {
                version: 'detect',
            },
        },
    },
    {
        // Test files run on {% if cookiecutter.frontend_style == WEBAPP %}Jest{% else %}Vitest (with jest-style globals){% endif %}
        files: ['webapp/src/**/*.{test,spec}.*', 'webapp/src/test-*'],
        languageOptions: {
            globals: {
                ...globals.jest,
                ...globals.node,
            },
        },
        rules: {
            // Test helpers don't need prop validation
            'react/prop-types': 'off',
        },
    },
{%- if cookiecutter.frontend_style == WEBAPP %}
    {
        // Storybook 6 config files are CommonJS
        files: ['webapp/src/.storybook/**/*.{js,jsx}'],
        languageOptions: {
            sourceType: 'commonjs',
            globals: {
                ...globals.node,
                ...globals.browser,
            },
        },
{%- if cookiecutter.webapp_typescript == YES %}
        rules: {
            '@typescript-eslint/no-require-imports': 'off',
        },
{%- endif %}
    },
{%- endif %}
    // Keep prettier last so it disables any conflicting style rules
    eslintConfigPrettier,
];
