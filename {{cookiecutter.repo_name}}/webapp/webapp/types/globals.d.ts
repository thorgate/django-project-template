// Globals provided by the Django page (see templates/base.html) and the
// Django JavaScriptCatalog view.

interface DjConstUser {
    id: number;
    email: string;
    name: string;
}

interface DjConst {
    DEBUG: string;
    SITE_URL: string;
    STATIC_URL: string;
    SENTRY_DSN: string;
    SENTRY_ENVIRONMENT: string;
    PROJECT_TITLE: string;
    user: DjConstUser | null;
    // django-reverse-js url resolvers; mocked as a plain function in tests
    reverse:
        | Record<string, (...params: Array<string | number>) => string>
        | ((urlName: string, ...params: Array<string | number>) => string);
    [key: string]: unknown;
}

interface DjangoCatalog {
    gettext: (value: string) => string;
    pgettext: (context: string, value: string) => string;
    ngettext: (singular: string, plural: string, objectCount: number) => string;
    npgettext: (
        context: string,
        singular: string,
        plural: string,
        objectCount: number,
    ) => string;
    interpolate: (
        formats: string,
        obj?: Array<string | number> | Record<string, string | number>,
        named?: boolean,
    ) => string;
}

declare global {
    interface Window {
        django?: DjangoCatalog;
        DJ_CONST: DjConst;
    }

    // Webpack hot module replacement API (not available under Vite)
    interface NodeModule {
        hot?: {
            accept(path: string, callback: () => void): void;
        };
    }

    // eslint-disable-next-line no-var, vars-on-top
    var DJ_CONST: DjConst;
    // eslint-disable-next-line no-var, vars-on-top
    var django: DjangoCatalog;
}

export {};
