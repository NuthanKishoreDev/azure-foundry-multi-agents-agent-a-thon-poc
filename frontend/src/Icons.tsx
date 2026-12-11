const paths = {
  mail: 'M3 5h18v14H3z M3 6l9 7 9-7',
  stack: 'M4 7l8-4 8 4-8 4z M4 12l8 4 8-4 M4 17l8 4 8-4',
  arrow: 'M4 12h15 M14 6l6 6-6 6',
  pulse: 'M2 12h5l3-7 4 14 3-7h5',
  check: 'M4 12l5 5L20 6',
  book: 'M12 6v14 M3 4c4-1 6 0 9 2 3-2 5-3 9-2v14c-4-1-6 0-9 2-3-2-5-3-9-2z',
  route: 'M4 6h8a4 4 0 010 8H9a3 3 0 000 6h8 M14 17l3 3-3 3',
  search: 'M15 15l6 6 M17 10a7 7 0 11-14 0 7 7 0 0114 0',
  flag: 'M5 21V4c5-4 9 4 15 0v10c-6 4-10-4-15 0',
};
export function Icon({name, size = 20}: {name: keyof typeof paths; size?: number}) {
  return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.65" strokeLinecap="round" strokeLinejoin="round"><path d={paths[name]}/></svg>;
}
export function SignalArt() {
  return <svg className="signal-art" aria-hidden="true" viewBox="0 0 260 150" fill="none"><defs><pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#80c6b8" opacity=".42"/></pattern></defs><rect width="260" height="150" fill="url(#dots)"/><g transform="translate(130 80)" strokeLinejoin="round"><path d="M-78 12L0-32l78 44L0 56z" fill="#224e59" stroke="#76b2a7"/><path d="M-78 0L0-44l78 44L0 44z" fill="#407974" stroke="#9dd2be"/><path d="M-78-13L0-57l78 44L0 31z" fill="#9bd8bb" stroke="#d6f4cf"/><path d="M-49-14l48-27 47 27L0 13z M-49-14l47 4 48-4" stroke="#24564e" strokeWidth="2.5"/><path d="M-112 12l22-12m177 26 21-12m-104-69v-16" stroke="#aad8c3" strokeDasharray="3 3"/></g></svg>;
}
