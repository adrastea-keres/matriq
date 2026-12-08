import "./MembersSection.css";

type MemberCard = {
    name: string,
    role: string,
    picture: string,
    details: string,
};

export default function MembersSection() {
    const memberCards: MemberCard[] = [
        {
            name: "Dominic Escobio",
            role: "Full Stack Developer",
            picture: "",
            details: "Develops and integrates the front-end and back-end components of MatriQ, ensuring the platform's functionality, performance, and overall system integration.",
        },
        {
            name: "Madeline Ballesteros",
            role: "UI/UX Lead Designer",
            picture: "",
            details: "Leads the design direction of MatriQ, creating intuitive interfaces and user-centered experiences through thoughtful design and prototyping.",
        },
        {
            name: "Mickel Rivera",
            role: "UI/UX Assistant Designer",
            picture: "",
            details: "Focuses on user flows, navigation, and usability to ensure a smooth and accessible experience throughout the platform.",
        },
        {
            name: "Ericka Pandez",
            role: "Quality Assurance Specialist",
            picture: "",
            details: "Evaluates the platform's functionality and usability by identifying issues, testing features, and ensuring the quality of the overall application.",
        },
        {
            name: "Gerome Rebato",
            role: "UI/UX Assistant Designer",
            picture: "",
            details: "Designs the visual elements of MatriQ, developing consistent layouts, interface components, and design systems that support a clear user experience.",
        },
        {
            name: "Eunice Fernandez",
            role: "Data Researcher & Assurance",
            picture: "",
            details: "Researches and prepares relevant sample datasets and real-world data scenarios to support the platform's statistical and mathematical features.",
        },
    ];

    return <article className="member-cards">
        {memberCards.map((memberCard: MemberCard, index: number) => (
            <article
                key={index}
                className="member-card"
            >
                <header className="member-card-header">
                    <div className="member-card-header-details">
                        <span className="member-name">
                            {memberCard.name}
                        </span>

                        <span className="member-role">
                            {memberCard.role}
                        </span>
                    </div>
                </header>

                <span className="member-card-divider" />

                <div className="member-card-body">
                    <p className="member-card-content">
                        {memberCard.details}
                    </p>
                </div>
            </article>
        ))}
    </article>
}