import React from "react";
import "../Styles/LandingPage.css";
import { TextGenerateEffect } from "./TextGenerationEffect";


export default function LandingPage(): React.JSX.Element {
  return (
    <div className="landing-page">
      <nav className="navbar">
        <div className="navbar-inner">
          <span className="logo">KineX</span>
        </div>
      </nav>

      <section className="hero">
        {/* <div className="hero-badge">🚀 Welcome</div> */}

        <h1 className="hero-heading">
          Ask. Retrieve.
          <br />
          <span className="hero-accent">Understand.</span>
        </h1>

        <p className="hero-sub">
          <TextGenerateEffect
            words="KineX gives Evidence-Informed AI for Human Movement Science."
            repeat={true}
            repeatDelay={2}
          />
        </p>

        <div className="hero-ctas">
          <a href="/chat" className="btn-primary">
            Try KineX ...
          </a>
        </div>
      </section>

      <footer className="footer">
        <div className="footer-inner">
          <span className="footer-logo">KineX</span>

          <p className="footer-copy">
            © {new Date().getFullYear()} KineX Inc. All rights reserved.
          </p>

          <div className="footer-links">
            {["Privacy", "Terms", "Security", "Status"].map((item) => (
              <a
                key={item}
                href={`#${item.toLowerCase()}`}
                className="footer-link"
              >
                {item}
              </a>
            ))}
          </div>
        </div>
      </footer>
    </div>
  );
}