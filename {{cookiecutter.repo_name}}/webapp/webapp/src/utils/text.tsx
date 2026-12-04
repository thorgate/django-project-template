import React, { ReactNode } from 'react';

export default function nl2br(text: string): ReactNode[] {
    const res: ReactNode[] = [];
    text.split('\n').forEach((x, i) => {
        if (i !== 0) {
            res.push(<br key={`br-${i}`} />); // eslint-disable-line react/no-array-index-key
        }

        res.push(x);
    });

    return res;
}

if (
    typeof window !== 'undefined' &&
    (!window.django || !window.django.gettext)
) {
    const docsUrl =
        'https://docs.djangoproject.com/en/2.2/topics/i18n/translation/#module-django.views.i18n';
    // eslint-disable-next-line no-console
    console.error(
        'Did not find window.gettext - is Django JavascriptCatalog installed correctly?'
    );
    // eslint-disable-next-line no-console
    console.error(`  see more at ${docsUrl}`);
}

export const gettext = (value: string): string => django.gettext(value);

export const pgettext = (context: string, value: string): string =>
    django.pgettext(context, value);

export const ngettext = (
    singular: string,
    plural: string,
    objectCount: number
): string => django.ngettext(singular, plural, objectCount);

export const npgettext = (
    context: string,
    singular: string,
    plural: string,
    objectCount: number
): string => django.npgettext(context, singular, plural, objectCount);

/**
 * The interpolate function dynamically populates a format string
 *
 * @example
 * const fmts = ngettext('There is %s object. Remaining: %s', 'There are %s objects. Remaining: %s', 11);
 * console.log(interpolate(fmts, [11, 20]) # 'There are 11 objects. Remaining: 20'
 *
 * @example
 *
 * const d = { count: 10, total: 50 };
 * const fmts = ngettext('Total: %(total)s, there is %(count)s object',
 *     'there are %(count)s of a total of %(total)s objects', d.count);
 * console.log(interpolate(fmts, d, true))
 */
export const interpolate = (
    formats: string,
    obj: Array<string | number> | Record<string, string | number>,
    named?: boolean
): string => django.interpolate(formats, obj, named);
