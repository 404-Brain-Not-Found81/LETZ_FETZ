'use strict';

function parseContent(text) {
  const app = window.TABLEVIEWER;
  const content = normalizeNewlines(text);
  const detected = detectDelimiterAndSplit(content);
  const candidate = detected.candidate;
  const split = detected.split;

  app.delimInfo = { name: candidate.name, sample: candidate.raw };

  const lines = content.split('\n').filter((line) => line.trim().length > 0);
  const matrix = lines.map(split);

  if (!matrix.length) {
    app.headers = [];
    app.rows = [];
    app.originalHeaderRow = null;
    return;
  }

  const isTextOnlyRow = (row) => row.every((cell) => Number.isNaN(parseFloat(cell)) && !/^\d{4}-\d{2}-\d{2}/.test(cell));
  let headerRows = [];

  for (let index = 0; index < Math.min(3, matrix.length); index += 1) {
    if (index === 0 || (isTextOnlyRow(matrix[index]) && matrix[index].length === matrix[0].length)) {
      headerRows.push(matrix[index]);
    } else {
      break;
    }
  }

  if (!headerRows.length) headerRows.push(matrix[0]);

  const width = headerRows[0].length;
  headerRows = headerRows.map((row) => {
    if (row.length < width) return row.concat(Array(width - row.length).fill(''));
    if (row.length > width) return row.slice(0, width);
    return row;
  });

  app.headers = Array.from({ length: width }, (_, columnIndex) => {
    return headerRows.map((row) => row[columnIndex] || '').join(' / ').trim() || `Spalte ${columnIndex + 1}`;
  });

  app.originalHeaderRow = headerRows[headerRows.length - 1].join('||');

  const data = matrix
    .slice(headerRows.length)
    .filter((row) => row.join('||') !== app.originalHeaderRow)
    .map((row) => {
      if (row.length < width) return row.concat(Array(width - row.length).fill(''));
      if (row.length > width) return row.slice(0, width);
      return row;
    });

  app.rows = data;
}
