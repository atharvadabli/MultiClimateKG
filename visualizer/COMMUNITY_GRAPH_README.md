# Community Graph

## What this view shows

The **Communities** button shows the paper knowledge graph as connected groups of objects. It is inspired by the community figure in the GraphRAG paper.

- Each circle is a knowledge-graph object.
- Larger circles have more connections.
- Nearby circles belong to the same connected community.
- The text inside a circle shows the object type and its degree (`d`).
- Lines show relations between objects.

The current view uses stable connected components so the display works locally without adding a new package. The graph data is kept unchanged, and the layout is ready for a Leiden community assignment later.

## How to use it

1. Start the visualizer from the repository root:

   ```powershell
   python .\visualizer\server.py --port 8765
   ```

2. Open `http://127.0.0.1:8765`.
3. Select a paper.
4. Click **Communities** in the Graph view.
5. Click a circle to inspect that object.
6. Click a connecting line to inspect the relationship.
7. Use the right-side inspector to follow the source object, claim, context, facet, or SourceBlock.

## What can be checked

The inspector helps review whether:

- Claims have a clear scope.
- Claims are connected to conditioning Facets.
- Claims point to supporting SourceBlocks.
- Contexts and transitions are connected correctly.
- States are connected to the claims that use them.
- Objects are isolated or unexpectedly disconnected.

## Existing graph views

- **Claims**: source State → Claim → outcome State.
- **Contexts**: parent Contexts and Context transitions.
- **Provenance**: one Claim and its supporting evidence.
- **Communities**: the connected knowledge graph overview.
