import "./FeaturesSection.css";

import {useState} from "react";

import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {faArrowRight} from "@fortawesome/free-solid-svg-icons";

import Modal from "../../utils/Modal/Modal.tsx";
import {Badge} from "../../utils/Badge/Badge.tsx";
import type {BadgeVariant} from "../../utils/Badge/Badge.tsx";

type Feature = {
    title: React.ReactNode,
    image: string,
    description: string,
    style: string,
    badge: BadgeVariant,
}

const features: Feature[] = [
    {
        title: <>Dataset Upload and<br /> Management</>,
        image: "/features-image-1.svg",
        description: "MatriQ provides users with an easy way to upload, organize, and manage datasets for statistical analysis and mathematical operations. Users can import files in CSV and Excel formats and access their data in one organized workspace.",
        style: "feature-light",
        badge: "accent",
    },
    {
        title: <>Statistical Analysis</>,
        image: "/features-image-2.svg",
        description: "MatriQ allows users to perform statistical calculations to better understand and interpret their datasets. It provides essential statistical tools that help identify patterns, measure relationships, and summarize numerical information.",
        style: "feature-accent",
        badge: "primary",
    },
    {
        title: <>Linear Algebra<br /> Operations</>,
        image: "/features-image-3.svg",
        description: "MatriQ offers a collection of mathematical tools designed to perform matrix and vector operations. Users can create custom matrices and vectors, select mathematical operations, and obtain calculated results through an interactive workspace.",
        style: "feature-dark",
        badge: "primary",
    },
    {
        title: <>Data Filtering and<br /> Customization</>,
        image: "/features-image-4.svg",
        description: "MatriQ allows users to customize their datasets based on their specific analytical needs. Through flexible filtering and data management tools, users can select relevant information and focus on particular variables or records.",
        style: "feature-light",
        badge: "primary-inverse",
    },
    {
        title: <>Interactive Visualizations</>,
        image: "/features-image-5.svg",
        description: "MatriQ transforms statistical results into visual representations that make data easier to understand and interpret. Through interactive charts and graphs, users can explore patterns, compare values, and identify important trends within their datasets.",
        style: "feature-light",
        badge: "accent",
    },
    {
        title: <>AI-Powered Insights</>,
        image: "/features-image-6.svg",
        description: "MatriQ aims to simplify data interpretation through AI-powered assistance. This feature helps users understand their analytical results by providing explanations, identifying patterns, and generating meaningful insights from their datasets.",
        style: "feature-accent",
        badge: "primary",
    },
];

export default function FeaturesSection() {
    const [selectedFeature, setSelectedFeature] = useState<Feature | null>(null);

    return <>
        <article className="features">
            {features.map((feature: Feature, index: number) => (
                <div
                    key={index}
                    className={`feature ${feature.style}`}
                >
                    <div className="feature-left">
                        <Badge as="header" className="feature-header" variant={feature.badge}>
                            {feature.title}
                        </Badge>

                        <span
                            className="feature-learn-more"
                            onClick={() => setSelectedFeature(feature)}
                        >
                        <span className="icon">

                            <FontAwesomeIcon icon={faArrowRight} />
                        </span>
                        <span className="text">Learn More</span>
                    </span>
                    </div>

                    <div className="feature-img">
                        <img
                            src={feature.image}
                            alt={feature.image}/>
                    </div>
                </div>
            ))}
        </article>

        {selectedFeature &&
            <Modal
                header={selectedFeature.title}
                onClose={() => setSelectedFeature(null)}
            >
                <img src={selectedFeature.image} alt={selectedFeature.image} />
                <p>{selectedFeature.description}</p>
            </Modal>
        }
    </>
}