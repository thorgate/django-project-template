/* eslint-disable import/no-extraneous-dependencies */
import { render as rtlRender } from '@testing-library/react';
import React, { ReactElement, ReactNode } from 'react';
import { Provider } from 'react-redux';

import createAppStore, { AppStore } from './store';

interface WrapperRenderOptions {
    store?: AppStore;
    [key: string]: unknown;
}

function render(
    ui: ReactElement,
    { store = createAppStore({}), ...renderOptions }: WrapperRenderOptions = {}
) {
    function Wrapper({ children }: { children?: ReactNode }) {
        return <Provider store={store}>{children}</Provider>;
    }
    return rtlRender(ui, { wrapper: Wrapper, ...renderOptions });
}

// re-export everything
export * from '@testing-library/react';

// override render method
export { render };
