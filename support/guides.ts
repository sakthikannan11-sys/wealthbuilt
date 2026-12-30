/** Guides used by the end-to-end tests. Titles match the published Markdown. */
export type Guide = {
  slug: string;
  categorySlug: string;
  title: string;
  readerQuestion: string;
  /** A rupee amount printed in that guide's worked example. */
  exampleAmount: string;
};

export const ctcGuide: Guide = {
  slug: 'from-ctc-to-the-money-you-can-assign',
  categorySlug: 'budgeting',
  title: 'From CTC to the money you can assign',
  readerQuestion: 'What can I actually assign each month?',
  exampleAmount: '₹27,633.33',
};

export const deliveryGuide: Guide = {
  slug: 'delivery-trade-charges',
  categorySlug: 'stock-investing',
  title: 'What a delivery trade costs when the price does not move',
  readerQuestion: 'Why do I get less back?',
  exampleAmount: '₹85.37',
};
