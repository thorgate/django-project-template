import React from 'react';
import { useDispatch, useSelector } from 'react-redux';

import { createTitle, selectTitle, setTitle } from '../../ducks/title';
import { AppDispatch } from '../../store';
import { useEffectOnce } from '../../utils/hooks';
import Counter from '../Counter';
import WelcomeTest from '../WelcomeTest';
import styles from './HelloWorld.module.scss';

interface HelloWorldBaseProps {
    title: string;
}

export const HelloWorldBase = ({ title }: HelloWorldBaseProps) => (
    <>
        <h1 className={styles.title}>{title}</h1>
        <Counter />
        <WelcomeTest name="from TypeScript" />
    </>
);

const HelloWorld = () => {
    const dispatch = useDispatch<AppDispatch>();

    useEffectOnce(() => {
        dispatch(setTitle('Hello world from Redux!'));
        dispatch(createTitle('and from async too'));
        return true;
    }, []);

    const title = useSelector(selectTitle);

    return <HelloWorldBase title={title} />;
};

export default HelloWorld;
