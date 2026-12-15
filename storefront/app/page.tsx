import { redirect } from "next/navigation";
import { products } from "@/lib/products";

export default function HomePage() {
  redirect(`/${products[0].slug}`);
}
