import classic from "@/data/classic.json";
import hazelnut from "@/data/hazelnut.json";

export type Product = {
  slug: string;
  shortName: string;
  heading: string;
  tastingNotes: string;
  image: string;
  imageAlt: string;
  name: string;
  pack: string;
  description: string;
  price: number;
  mrp: number;
  benefits: string[];
  ingredients: string;
  serve: string;
  faqs: Array<{question: string; answer: string}>;
  reviews: Array<{author: string; rating: number; text: string}>;
};

export const products: readonly Product[] = [classic, hazelnut];
export const rupees = new Intl.NumberFormat("en-IN", {style: "currency", currency: "INR", maximumFractionDigits: 0});
