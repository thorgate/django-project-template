/* eslint-disable jest/valid-title */
import { composeStories, setProjectAnnotations } from '@storybook/react';
import { render } from '@testing-library/react';
import React from 'react';

import * as previewAnnotations from './.storybook/preview';

// Portable-stories based replacement for @storybook/addon-storyshots,
// which does not exist for Storybook 8.
// See https://storybook.js.org/docs/writing-tests/snapshot-testing
const annotations = setProjectAnnotations([previewAnnotations]);

beforeAll(() => annotations.beforeAll?.());

type StoriesModule = Parameters<typeof composeStories>[0];

const storyModules = import.meta.glob('./**/*.stories.@(js|jsx|ts|tsx)', {
    eager: true,
});

describe('Storyshots', () => {
    Object.entries(storyModules).forEach(([modulePath, mod]) => {
        const stories = composeStories(mod as StoriesModule);

        describe(modulePath, () => {
            Object.entries(stories).forEach(([storyName, story]) => {
                const Story = (story as unknown) as React.ComponentType;
                test(storyName, () => {
                    const { container } = render(<Story />);
                    expect(container).toMatchSnapshot();
                });
            });
        });
    });
});
