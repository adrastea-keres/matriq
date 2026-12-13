import "./Hero.css";

import {LinkButton} from "../../utils/Button/Button.tsx";

export default function Hero() {
    return <main className="hero">
        <section className="hero-left">
            <h1 className="hero-left-headline">
                Analyze and understand your data with <span className="accent-dark">MatriQ</span>
            </h1>

            <div className="hero-left-subline">
                Upload your numerical datasets, perform statistical and linear algebra operations, and explore your results through numerical summaries, matrices, and interactive visualizations—all enhanced with AI-powered insights.
            </div>

            <LinkButton
                href="/workspace/"
                buttonType="accent"
            >
                Get Started
            </LinkButton>
        </section>

        <section className="hero-right">
            <img src="/hero-image.svg" alt="Hero image"/>
        </section>
    </main>
}