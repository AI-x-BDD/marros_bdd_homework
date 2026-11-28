/* The pages of the notes, one per topic the homework researched, and the page on what the
   skills take from them. Each shelf has a directory of its own; the top bar links the shelves.
   site.js builds both from this list. */
const COURSE = {
  shelves: [
    { id: 'notes', title: '主題筆記', page: 'double-diamond.html' },
    { id: 'picks', title: '收錄決策', page: 'skill-picks.html' },
  ],
  pages: [
    { id: 'double-diamond', label: '01', title: '雙鑽石與創新框架', page: 'double-diamond.html', shelf: 'notes' },
    { id: 'conventional-commits', label: '02', title: 'Conventional Commits', page: 'conventional-commits.html', shelf: 'notes' },
    { id: 'trunk-based-development', label: '03', title: '主幹開發', page: 'trunk-based-development.html', shelf: 'notes' },
    { id: 'skill-picks', title: '收錄決策', page: 'skill-picks.html', shelf: 'picks' },
  ],
  lessons: {},
};
