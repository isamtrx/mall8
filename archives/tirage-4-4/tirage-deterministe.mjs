export function nextLcg32(state) {
  return (Math.imul(state, 1664525) + 1013904223) >>> 0;
}
