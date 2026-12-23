import "./LandingPage.css";

import LandingPageNavbar from "./LandingPageNavbar/LandingPageNavbar.tsx";
import Hero from "./Hero/Hero.tsx";
import Section from "./Section/Section.tsx";
import FeaturesSection from "./FeaturesSection/FeaturesSection.tsx";
import HowItWorksSection from "./HowItWorksSection/HowItWorksSection.tsx";
import MembersSection from "./MembersSection/MembersSection.tsx";
import ContactUsSection from "./ContactUsSection/ContactUsSection.tsx";
import AboutFooter from "./AboutFooter/AboutFooter.tsx";

type Section = {
    title: string,
    description: string,
    sectionBody: React.ReactNode,
    id: string,
}

export default function LandingPage() {
    const sections: Section[] = [
        {
            title: "Features",
            description: "MatriQ provides tools for statistical analysis and linear algebra, allowing you to upload datasets, perform mathematical computations, visualize results, and understand the insights behind your data.",
            sectionBody: <FeaturesSection />,
            operation_result_id: "features",
        },
        {
            title: "How It Works",
            description: "MatriQ makes data analysis easier by guiding you through dataset importing, operation configuration, computation, and result interpretation.",
            sectionBody: <HowItWorksSection />,
            operation_result_id: "",
        },
        {
            title: "About Us",
            description: "MatriQ is brought to life by a team of six aspiring IT professionals, combining our skills in development, design, testing, and data research to make statistical analysis and linear algebra more accessible and understandable.",
            sectionBody: <MembersSection />,
            operation_result_id: "about-us",
        },
        {
            title: "Contact Us",
            description: "Have questions, suggestions, or feedback about MatriQ? Get in touch with our team. We'd love to hear from you.",
            sectionBody: <ContactUsSection />,
            operation_result_id: "",
        },
    ];

    return <div className="landing-page">
        <LandingPageNavbar />
        <Hero />

        {sections.map((section, index) => (
            <Section
                key={index}
                title={section.title}
                description={section.description}
                id={section.id}
            >
                {section.sectionBody}
            </Section>
        ))}

        <AboutFooter />
    </div>
}