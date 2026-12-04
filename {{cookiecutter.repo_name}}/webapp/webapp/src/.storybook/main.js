const makeConfig = require('../../webpack/config.base');

// Use the base config directly: the dev config adds the react-refresh
// dev-server plugin, which neither Storybook nor Jest (storyshots) can load.
const baseConfig = makeConfig({
    filenameTemplate: 'webapp/[name]',
    mode: 'development',
    devtool: 'eval-source-map',
    minimize: false,
    publicPath: '/assets/',
});

module.exports = {
    webpackFinal: (config) => {
        return {
            ...config,
            module: {
                ...config.module,
                rules: baseConfig.module.rules,
            },
            plugins: baseConfig.plugins.concat(config.plugins),
            resolve: {
                modules: baseConfig.resolve.modules.concat(
                    config.resolve.modules || [],
                ),
            },
        };
    },
    stories: ['../**/*.stories.[tj]s?(x)'],
};
