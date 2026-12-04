import '../../static/styles-src/main.scss';

import * as Sentry from '@sentry/react';
import React from 'react';
import { createRoot } from 'react-dom/client';
import { Provider } from 'react-redux';

import HelloWorld from './components/HelloWorld';
import renderNavigationBar from './components/NavigationBar';
import configureAppStore from './store';

// Configure Sentry in deployed envs
if (process.env.NODE_ENV === 'production') {
    Sentry.init({
        dsn: DJ_CONST.SENTRY_DSN,
        environment: DJ_CONST.SENTRY_ENVIRONMENT,
    });

    // handle rejected promises
    window.addEventListener('unhandledrejection', (evt) => {
        Sentry.captureException(evt.reason);
    });
    // If we have authenticated user, pass its data on to Sentry
    const { user } = DJ_CONST;
    if (user) {
        Sentry.configureScope((scope) => {
            scope.setUser({
                id: String(user.id),
                email: user.email,
            });
            Sentry.setContext('name', { name: user.name });
        });
    }
}

// Create Redux store
const store = configureAppStore({});

function initNavigationBar() {
    renderNavigationBar('navigation-bar');
}

function init() {
    const elem = document.getElementById('hello-container');
    if (!elem) {
        return;
    }

    const root = createRoot(elem);
    root.render(
        <Provider store={store}>
            <HelloWorld />
        </Provider>
    );
}

// Both init functions are no-ops when their mount point is not on the page,
// so the app can bootstrap itself on every page load.
function start() {
    initNavigationBar();
    init();
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
} else {
    start();
}

export { init, initNavigationBar };
