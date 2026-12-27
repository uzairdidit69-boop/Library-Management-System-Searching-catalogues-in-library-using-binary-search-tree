import type { BSTNode } from "../types";

interface PositionedNode {
  node: BSTNode;
  x: number;
  y: number;
  leftX?: number;
  leftY?: number;
  rightX?: number;
  rightY?: number;
}

interface BSTVisualizerProps {
  tree: BSTNode | null;
  highlightedTitles?: string[];
  onSelectBook?: (title: string) => void;
}

export function BSTVisualizer({
  tree,
  highlightedTitles = [],
  onSelectBook,
}: BSTVisualizerProps) {
  if (!tree) {
    return (
      <div className="bst-empty">
        The Binary Search Tree is currently empty. Add books to build the sorted tree.
      </div>
    );
  }

  const highlightedSet = new Set(highlightedTitles.map((t) => t.toLowerCase()));
  const nodes: PositionedNode[] = [];
  let maxDepth = 0;

  // Assign in-order x positions for clean non-overlapping tree layout
  let counter = 0;
  const coords = new Map<BSTNode, { x: number; y: number }>();

  function measure(node: BSTNode | null, depth: number) {
    if (!node) return;
    maxDepth = Math.max(maxDepth, depth);
    measure(node.left, depth + 1);
    const x = counter++ * 135 + 85;
    const y = depth * 92 + 52;
    coords.set(node, { x, y });
    measure(node.right, depth + 1);
  }

  measure(tree, 0);

  function collect(node: BSTNode | null) {
    if (!node) return;
    const pos = coords.get(node)!;
    const leftPos = node.left ? coords.get(node.left) : undefined;
    const rightPos = node.right ? coords.get(node.right) : undefined;
    nodes.push({
      node,
      x: pos.x,
      y: pos.y,
      leftX: leftPos?.x,
      leftY: leftPos?.y,
      rightX: rightPos?.x,
      rightY: rightPos?.y,
    });
    collect(node.left);
    collect(node.right);
  }

  collect(tree);

  const width = Math.max(counter * 135 + 80, 620);
  const height = (maxDepth + 1) * 92 + 44;

  return (
    <div className="bst-scroll">
      <svg width={width} height={height} className="bst-svg" role="img" aria-label="Book Binary Search Tree">
        {/* Edges */}
        {nodes.map((item) => (
          <g key={`edges-${item.node.book.id}`}>
            {item.leftX !== undefined && item.leftY !== undefined && (
              <line
                x1={item.x}
                y1={item.y}
                x2={item.leftX}
                y2={item.leftY}
                className="bst-edge"
              />
            )}
            {item.rightX !== undefined && item.rightY !== undefined && (
              <line
                x1={item.x}
                y1={item.y}
                x2={item.rightX}
                y2={item.rightY}
                className="bst-edge"
              />
            )}
          </g>
        ))}

        {/* Nodes */}
        {nodes.map((item) => {
          const { book } = item.node;
          const isHighlighted = highlightedSet.has(book.title.toLowerCase());
          const outOfStock = book.quantity <= 0;
          const shortTitle =
            book.title.length > 16 ? `${book.title.slice(0, 15)}…` : book.title;

          return (
            <g
              key={book.id}
              transform={`translate(${item.x}, ${item.y})`}
              className={`bst-node ${isHighlighted ? "bst-node-active" : ""} ${
                outOfStock ? "bst-node-oos" : ""
              }`}
              onClick={() => onSelectBook?.(book.title)}
              style={{ cursor: onSelectBook ? "pointer" : "default" }}
            >
              <title>
                {book.title} — Qty: {book.quantity}
              </title>
              <rect x={-62} y={-24} width={124} height={48} rx={10} />
              <text y={-4} textAnchor="middle" className="bst-node-title">
                {shortTitle}
              </text>
              <text y={14} textAnchor="middle" className="bst-node-qty">
                Qty: {book.quantity}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
