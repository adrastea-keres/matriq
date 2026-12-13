import "./ContactUsSection.css";

import emailjs from "@emailjs/browser";
import {useState, useRef} from "react";
import {useMutation} from "@tanstack/react-query";

import {faCircleInfo} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";

import {Form, FormSubmit} from "../../utils/Form/Form.tsx";

type InquiryType = "Say Hi" | "Get a Quote";

type TemplateParams = {
    inquiry_type: InquiryType;
    name: string;
    email: string;
    message: string;
};

export default function ContactUsSection() {
    const [inquiryType, setInquiryType] = useState<InquiryType>("Say Hi");
    const formRef = useRef<HTMLFormElement>(null);

    const sendEmail = useMutation({
        mutationFn: async (params: TemplateParams) => {
            return emailjs.send(
                "service_stysius",
                "template_npzc7zj",
                params,
                {
                    publicKey: "PDMR4sxC5lInCQzPz",
                }
            );
        },

        onSuccess: () => {
            formRef.current?.reset();
            setInquiryType("Say Hi");
        },
    });

    const handleSubmit = (e: React.SubmitEvent<HTMLFormElement>) => {
        e.preventDefault()

        const formData = new FormData(e.currentTarget);

        const templateParams: TemplateParams = {
            inquiry_type: inquiryType,
            name: String(formData.get("name") || ""),
            email: String(formData.get("email") || ""),
            message: String(formData.get("message") || ""),
        };

        sendEmail.mutate(templateParams);
    };

    return <article className="contact-us">
        <div className="contact-form">
            <Form ref={formRef} onSubmit={handleSubmit}>
                <div className="input-group">
                    <div className="input-radio-group">
                        <div className="input-item">
                            <input
                                className="input-radio"
                                type="radio"
                                name="inquiryType"
                                value="Say Hi"
                                checked={inquiryType === "Say Hi"}
                                onChange={() =>
                                    setInquiryType("Say Hi")
                                }
                            />
                            <label>Say Hi</label>
                        </div>

                        <div className="input-item">
                            <input
                                className="input-radio"
                                type="radio"
                                name="inquiryType"
                                value="Get a Quote"
                                checked={inquiryType === "Get a Quote"}
                                onChange={() =>
                                    setInquiryType("Get a Quote")
                                }
                            />
                            <label>Get A Quote</label>
                        </div>
                    </div>

                    <div className="input-item">
                        <label htmlFor="name">Name</label>
                        <input
                            className="input-textbox"
                            type="text"
                            id="name"
                            name="name"
                            placeholder="Name"
                        />
                    </div>

                    <div className="input-item">
                        <label htmlFor="email">Email*</label>
                        <input
                            className="input-textbox"
                            type="email"
                            id="email"
                            name="email"
                            placeholder="Email"
                            required
                        />
                    </div>

                    <div className="input-item">
                        <label htmlFor="message">Message*</label>
                        <textarea
                            className="input-textarea"
                            id="message"
                            name="message"
                            placeholder="Message"
                            required
                        />
                    </div>
                </div>

                <FormSubmit disabled={sendEmail.isPending}>
                    {sendEmail.isPending ? "Sending..." : "Send Message"}
                </FormSubmit>
            </Form>


            {sendEmail.isSuccess && (
                <div className="banner banner-success">
                        <span className="banner-icon">
                            <FontAwesomeIcon icon={faCircleInfo} />
                        </span>

                    <span className="banner-text">
                            Message sent successfully!
                        </span>
                </div>
            )}

            {sendEmail.isError && (
                <div className="banner banner-error">
                        <span className="banner-icon">
                            <FontAwesomeIcon icon={faCircleInfo} />
                        </span>

                    <span className="banner-text">
                            Failed to send message. Please try again.
                        </span>
                </div>
            )}
        </div>
        
        <div className="contact-us-image">
            <img src="/contact-us-image.svg" alt="Contact Us"/>
        </div>
    </article>
}