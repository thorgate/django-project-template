import React from 'react';
import { Provider } from 'react-redux';

import './globals';
import createAppStore from '../store';

const store = createAppStore({});

const preview = {
    decorators: [
        (Story: React.ComponentType) => (
            <Provider store={store}>
                <Story />
            </Provider>
        ),
    ],
};

export default preview;
