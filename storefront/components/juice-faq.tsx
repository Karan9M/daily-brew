"use client";

import * as Accordion from "@radix-ui/react-accordion";
import type { Product } from "@/lib/products";

export function JuiceFaq({faqs, defaultOpen}: {faqs: Product["faqs"]; defaultOpen?: string}) {
  return <Accordion.Root type="single" collapsible className="faq-list" defaultValue={defaultOpen}>
    {faqs.map(({question, answer}) => <Accordion.Item key={question} value={question} className="faq-item">
      <Accordion.Header>
        <Accordion.Trigger className="faq-trigger">
          <span className="faq-question">{question}</span><span className="faq-icon" aria-hidden="true">+</span>
        </Accordion.Trigger>
      </Accordion.Header>
      <Accordion.Content className="faq-panel">
        <div className="faq-panel-inner"><p className="faq-answer">{answer}</p></div>
      </Accordion.Content>
      <div className="faq-rule" />
    </Accordion.Item>)}
  </Accordion.Root>;
}
