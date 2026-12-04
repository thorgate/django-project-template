import React, { useCallback, useState } from 'react';

interface CounterProps {
    initialCount?: number;
}

const Counter = ({ initialCount = 0 }: CounterProps) => {
    const [count, setCount] = useState(initialCount);
    const increment = useCallback(() => setCount(count + 1), [count]);

    return (
        <div>
            <h2>Count: {count}</h2>
            <button type="button" onClick={increment}>
                Increment
            </button>
        </div>
    );
};

export default Counter;
