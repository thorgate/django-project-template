import '../../../static/styles-src/main.scss';

globalThis.django = {
    // Translation functions are provided by djangos jsi18n and are global
    // some very simple implementations here based on the ones from jsi18n
    gettext: (text: string) => text,
    ngettext: (a: string, b: string, count: number) => (count === 1 ? a : b),
    interpolate: (
        fmt: string,
        obj?: Array<string | number> | Record<string, string | number>,
        named?: boolean,
    ) => {
        if (!obj) {
            return fmt;
        }
        if (named) {
            const values = obj as Record<string, string | number>;
            return fmt.replace(/%\(\w+\)s/g, (match) =>
                String(values[match.slice(2, -2)]),
            );
        }
        const values = [...(obj as Array<string | number>)];
        return fmt.replace(/%s/g, () => String(values.shift()));
    },
    pgettext: (context: string, msgid: string) => {
        let value = globalThis.django.gettext(`${context}\x04${msgid}`);
        if (value.indexOf('\x04') !== -1) {
            value = msgid;
        }
        return value;
    },
    npgettext: (
        context: string,
        singular: string,
        plural: string,
        objectCount: number,
    ) => (objectCount !== 1 ? plural : singular),
};

globalThis.DJ_CONST = {
    user: {
        id: 1,
        email: 'r@r.ee',
        name: 'Example User',
    },
    PROJECT_TITLE: '{{ cookiecutter.project_title }}',
    SITE_URL: '127.0.0.1:8000',
    STATIC_URL: '/static/',
    reverse: (text: string) => text,
} as typeof DJ_CONST;
