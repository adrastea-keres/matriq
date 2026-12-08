import "./HowItWorksSection.css";
import {faMinus, faPlus} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {useState} from "react";

type Accordion = {
    title: string,
    description: string,
}

export default function HowItWorksSection() {
    const [openAccordions, setOpenAccordions] = useState([]);

    const toggleAccordion = (index: number) => {
        setOpenAccordions(prev =>
            prev.includes(index)
                ? prev.filter(i => i !== index)
                : [...prev, index]
        );
    };

    const accordions: Accordion[] = [
        {
            title: "Upload Your Dataset",
            description: "Import your Excel or CSV file containing structured numerical data.",
        },
        {
            title: "Choose Your Operations",
            description: "Select the statistical computations or linear algebra operations you want to perform.",
        },
        {
            title: "Generate Your Results",
            description: "Let MatriQ process your data and display the corresponding numerical results, matrices, and visualizations",
        },
        {
            title: "Explore and Understand",
            description: "Examine your results and use AI-powered insights to better understand the mathematical meaning behind your data.",
        },
    ];

    return <article className="accordions">
        {accordions.map((accordion: Accordion, index: number) => (
            <div
                key={index}
                className={`accordion ${openAccordions.includes(index) ? 'accordion-open' : ''}`}
            >
                <header className="accordion-header">
                    <div className="accordion-header-details">
                        <span className="accordion-number">
                            {String(index + 1).padStart(2, '0')}
                        </span>

                            <span className="accordion-title">
                            {accordion.title}
                        </span>
                    </div>

                    <span
                        className="accordion-toggle"
                        onClick={() => toggleAccordion(index)}
                    >
                        {openAccordions.includes(index) ?
                            <FontAwesomeIcon icon={faMinus} /> :
                            <FontAwesomeIcon icon={faPlus} />
                        }
                    </span>
                </header>

                <section className="accordion-body">
                    <div className="accordion-body-wrapper">
                        <span className="accordion-divider"></span>

                        <p className="accordion-content">{accordion.description}</p>
                    </div>
                </section>
            </div>
        ))}
    </article>
}