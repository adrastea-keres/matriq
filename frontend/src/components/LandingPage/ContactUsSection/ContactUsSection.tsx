import "./ContactUsSection.css";
import emailjs from "@emailjs/browser";
import {useState} from "react";

type InquiryType = "Say Hi" | "Get a Quote";

export default function ContactUsSection() {
    const [inquiryType, setInquiryType] = useState<InquiryType>("Say Hi");
    const [loading, setLoading] = useState(false);
    const [status, setStatus] = useState("");

    const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
        e.preventDefault();

        const form = e.currentTarget;
        setLoading(true);
        setStatus("");

        const formData = new FormData(form);

        const templateParams = {
            inquiry_type: inquiryType,
            name: String(formData.get("name") || ""),
            email: String(formData.get("email") || ""),
            message: String(formData.get("message") || ""),
        };

        try {
            await emailjs.send(
                "service_stysius",
                "template_npzc7zj",
                templateParams,
                {
                    publicKey: "PDMR4sxC5lInCQzPz",
                }
            );

            setStatus("Message sent successfully!");
            form.reset();
            setInquiryType("Say Hi");

        } catch (error) {
            console.error("Email error:", error);
            setStatus("Failed to send message. Please try again.");

        } finally {
            setLoading(false);
        }
    };

    return <article className="contact-us">
        <form className="contact-form" onSubmit={handleSubmit}>
            <div className="form-options">
                <label className="radio-option">
                    <input
                        type="radio"
                        className="button-base button-radio"
                        name="inquiryType"
                        value="Say Hi"
                        checked={inquiryType === "Say Hi"}
                        onChange={() => setInquiryType("Say Hi")}
                    />
                    <span>Say Hi</span>
                </label>

                <label className="radio-option">
                    <input
                        type="radio"
                        className="button-base button-radio"
                        name="inquiryType"
                        value="Get a Quote"
                        checked={inquiryType === "Get a Quote"}
                        onChange={() => setInquiryType("Get a Quote")}
                    />
                    <span>Get a Quote</span>
                </label>
            </div>

            <div className="form-group">
                <label htmlFor="name">Name</label>
                <input
                    type="text"
                    id="name"
                    name="name"
                    placeholder="Name"
                />
            </div>

            <div className="form-group">
                <label htmlFor="email">Email*</label>
                <input
                    type="email"
                    id="email"
                    name="email"
                    placeholder="Email"
                    required
                />
            </div>

            <div className="form-group">
                <label htmlFor="message">Message*</label>
                <textarea
                    id="message"
                    name="message"
                    placeholder="Message"
                    required
                />
            </div>

            <button
                type="submit"
                className="form-submit button-base"
                disabled={loading}
            >
                {loading ? "Sending..." : "Send Message"}
            </button>

            {status && (
                <p role="status" className="form-status">
                    {status}
                </p>
            )}
        </form>
        
        <div className="contact-us-image">
            <img src="/contact-us-image.svg" alt="Contact Us"/>
        </div>
    </article>
}