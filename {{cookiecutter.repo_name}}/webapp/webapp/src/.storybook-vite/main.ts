import type { StorybookConfig } from '@storybook/react-vite';
import { mergeConfig } from 'vite';

import appConfig from '../../../vite.config';

const config: StorybookConfig = {
    framework: {
        name: '@storybook/react-vite',
        options: {},
    },
    stories: ['../**/*.stories.@(js|jsx|ts|tsx)'],
    async viteFinal(viteConfig) {
        return mergeConfig(viteConfig, {
            css: appConfig.css,
            resolve: appConfig.resolve,
        });
    },
};

export default config;
