// Mock global Django JavascriptCatalog methods
global.django = {
    gettext: (text: string) => text,
    pgettext: (context: string, text: string) => text,
    ngettext: (singular: string, plural: string, objectCount: number) =>
        objectCount !== 1 ? plural : singular,
    npgettext: (
        context: string,
        singular: string,
        plural: string,
        objectCount: number
    ) => (objectCount !== 1 ? plural : singular),
    interpolate: (formats: string) => formats,
};

// Mock global DJ_CONST.reverse (from https://github.com/ierror/django-js-reverse)
global.DJ_CONST = global.DJ_CONST || ({} as typeof DJ_CONST);
global.DJ_CONST.reverse = (
    urlName: string,
    ...params: Array<string | number>
) => `reverse('${urlName}', '${params.join(', ')}')`;
