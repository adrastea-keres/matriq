import "./MembersSection.css";

type MemberCard = {
    name: string,
    role: string,
    picture: string,
    details: string,
};

const memberCards: MemberCard[] = [
    {
        name: "Dominic Escobio",
        role: "Technical Lead & Full Stack Developer",
        picture: "",
        details: "Conceptualized MatriQ’s overall vision, designed its system architecture, and led the development by implementing the core frontend and backend features that brought the team’s plan to life.",
    },
    {
        name: "Madeline Ballesteros",
        role: "UI/UX Lead & Project Coordinator",
        picture: "",
        details: "Led the planning and development of MatriQ’s overall mockups, wireframes, visual design, and official branding while managing the main project directory and the dev team’s progress tracker.",
    },
    {
        name: "Mickel Rivera",
        role: "Navigation UI/UX Specialist",
        picture: "",
        details: "Designed MatriQ’s sidebar layout and navigation structure to organize datasets, variables, and analysis items for easy access.",
    },
    {
        name: "Ericka Pandez",
        role: "Technical Documentation and UI/UX Associate",
        picture: "",
        details: "Creates and maintains technical documentation while designing the variables and filtering interface to help users easily manage data fields and apply specific conditions for analysis.",
    },
    {
        name: "Gerome Rebato",
        role: "Workspace and Analysis UX Specialist",
        picture: "",
        details: "Designed MatriQ’s main workspace and results components, and analysis workflow to create a clear and user-friendly data analysis experience.",
    },
    {
        name: "Eunice Fernandez",
        role: "Data Researcher and Quality Assurance Specialist",
        picture: "",
        details: "Researches and prepares relevant sample datasets to support the MatriQ’s statistical and mathematical features, and evaluates its functionality and usability to ensure the quality of the overall web-application.",
    },
];

export default function MembersSection() {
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