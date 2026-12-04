module.exports = {
{%- if cookiecutter.webapp_typescript == YES %}
    extends: ['@thorgate/eslint-config-typescript'],
    parserOptions: {
        project: './tsconfig.json',
    },
{%- else %}
    extends: ['@thorgate/eslint-config'],
{%- endif %}
    rules: {
        // Default values are handled with ES6 default parameters instead of defaultProps
        'react/require-default-props': 0,
    },
    settings: {
        'import/resolver': {
            node: {}, // https://github.com/benmosher/eslint-plugin-import/issues/1396#issuecomment-511007063
{%- if cookiecutter.frontend_style == WEBAPP %}
            webpack: {
                config: 'webapp/webpack/config.dev.js',
            },
{%- endif %}
        },
    },

    overrides: [
        {
            "files": [
                "webapp/src/ducks/**/*.{js,jsx,ts,tsx}"
            ],
            "rules": {
                "no-param-reassign": 0,
            },
        },
    ],
};
