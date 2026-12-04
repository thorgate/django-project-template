import { Middleware, configureStore } from '@reduxjs/toolkit';
import logger from 'redux-logger';

import rootReducer, { RootState } from './reducers';

export default function configureAppStore(initialState: Partial<RootState>) {
    const store = configureStore({
        middleware: (getDefaultMiddleware) =>
            getDefaultMiddleware().concat([logger as Middleware]),
        reducer: rootReducer,
        preloadedState: initialState,
    });

    // Webpack hot module replacement; Vite handles HMR through its own runtime
    if (
        process.env.NODE_ENV !== 'production' &&
        typeof module !== 'undefined' &&
        module.hot
    ) {
        module.hot.accept('./reducers', () =>
            store.replaceReducer(rootReducer)
        );
    }

    return store;
}

export type AppStore = ReturnType<typeof configureAppStore>;
export type AppDispatch = AppStore['dispatch'];
