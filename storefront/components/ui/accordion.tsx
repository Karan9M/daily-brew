"use client";

// Local shadcn/ui source primitive, adapted from ui.shadcn.com/docs/components/accordion.
// Radix handles event semantics, keyboard navigation, focus and aria state.
import * as AccordionPrimitive from "@radix-ui/react-accordion";
import type { ComponentProps } from "react";

export function Accordion(props: ComponentProps<typeof AccordionPrimitive.Root>) {
  return <AccordionPrimitive.Root data-slot="accordion" {...props} />;
}
export function AccordionItem({className = "", ...props}: ComponentProps<typeof AccordionPrimitive.Item>) {
  return <AccordionPrimitive.Item data-slot="accordion-item" className={`border-b border-border ${className}`} {...props} />;
}
export function AccordionTrigger({children, className = "", ...props}: ComponentProps<typeof AccordionPrimitive.Trigger>) {
  return <AccordionPrimitive.Header>
    <AccordionPrimitive.Trigger data-slot="accordion-trigger" className={`group flex min-h-11 w-full items-center justify-between gap-4 py-3 text-left font-medium ${className}`} {...props}>
      {children}
      <span aria-hidden="true" className="shrink-0 group-data-[state=open]:hidden">+</span>
      <span aria-hidden="true" className="hidden shrink-0 group-data-[state=open]:inline">−</span>
    </AccordionPrimitive.Trigger>
  </AccordionPrimitive.Header>;
}
export function AccordionContent({children, className = "", ...props}: ComponentProps<typeof AccordionPrimitive.Content>) {
  return <AccordionPrimitive.Content data-slot="accordion-content" {...props}>
    <div className={`pb-3 text-muted-foreground ${className}`}>{children}</div>
  </AccordionPrimitive.Content>;
}
