import { globalIgnores } from "eslint/config";
import nextPlugin from "@next/eslint-plugin-next";
import eslintReact from "@eslint-react/eslint-plugin";
import importX from "eslint-plugin-import-x";
import tseslint from "typescript-eslint";
import prettier from "eslint-config-prettier/flat";

export default tseslint.config(
    globalIgnores([
        ".next/**",
        "out/**",
        "build/**",
        "next-env.d.ts",
        "public/**",
        "coverage/**",
        "*.config.js",
        "*.config.mjs",
        "scripts/**",
        "types/**/*.d.ts",
    ]),
    ...tseslint.configs.recommended,
    eslintReact.configs["recommended-typescript"],
    prettier,
    {
        linterOptions: {
            reportUnusedDisableDirectives: "off",
        },
        plugins: {
            "@next/next": nextPlugin,
            "import-x": importX,
        },
        rules: {
            ...nextPlugin.configs.recommended.rules,
            ...nextPlugin.configs["core-web-vitals"].rules,
            // The legacy SPA codebase predates the stricter defaults; keep
            // these as warnings instead of errors
            "@typescript-eslint/no-explicit-any": "warn",
            "@typescript-eslint/no-non-null-assertion": "off",
            "@typescript-eslint/no-unused-vars": "warn",
            "@typescript-eslint/ban-ts-comment": "warn",
            "@typescript-eslint/no-require-imports": "warn",
            "no-console": "warn",
            "import-x/no-default-export": "off",
            "import-x/order": "warn",
            "@eslint-react/jsx-no-useless-fragment": "warn",
        },
    },
    {
        files: [
            "lib/queries/queriesApi.generated.ts",
            "lib/queries/queriesApi.generated.base.ts",
        ],
        rules: {
            "@typescript-eslint/no-empty-object-type": "off",
            "@typescript-eslint/no-unsafe-function-type": "off",
        },
    },
);
