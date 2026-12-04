import { combineReducers } from '@reduxjs/toolkit';

import titleReducer from './ducks/title';

const rootReducer = combineReducers({
    title: titleReducer,
});

export type RootState = ReturnType<typeof rootReducer>;

export default rootReducer;
