import { useEffect, useRef } from "react";
import katex from "katex";
import "katex/dist/katex.min.css";

interface IMathDisplay {
    latex: string;
}

export default function MathDisplay({ latex }: IMathDisplay) {
    const containerRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        if (containerRef.current) {
            katex.render(latex, containerRef.current, {
                displayMode: true,
                throwOnError: false
            });
        }
    }, [latex]);

    return <div ref={containerRef} />;
}