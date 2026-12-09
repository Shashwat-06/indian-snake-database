// Look-alike pairs get one comparison page each, e.g. /compare/naja-kaouthia--naja-naja/
export const pairSlug = (a: string, b: string) => [a, b].sort().join("--");
export const splitPair = (pair: string) => pair.split("--") as [string, string];
