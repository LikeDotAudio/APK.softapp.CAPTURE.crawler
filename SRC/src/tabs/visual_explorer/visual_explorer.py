# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""visual_explorer.py — VisualExplorerTab, one class assembled from eight mixins
plus ttk.Frame.

The class body here is deliberately almost empty: it holds state and delegates.
Every behaviour lives in a mixin beside it, and the MRO below is the contract --
Python resolves left to right, so the order is not cosmetic and a rename that
reorders it changes which implementation wins.

What each contributes, in the order they are composed:

  UI               builds the canvas, toolbar and scrollbars
  Data             loads the analyzer's output into self.nodes / self.edges
  LayoutUniverse   the radial "universe" placement
  LayoutSugiyama   the layered DAG placement; both write node.x / node.y only
  Drawing          renders nodes and edges onto the canvas from those positions
  Interaction      pan, zoom, drag, select -- the only mixin binding events
  Highlight        selection and dependency emphasis, on top of Drawing
  Persistence      saves and restores layout to disk
  ContextMenu      the right-click menu, which calls into all of the above

The two layout mixins are alternatives, never both: each sets the same
coordinates, so whichever ran last wins. Drawing reads positions and must not
compute them; Highlight draws over Drawing and must run after it. Adding a mixin
means deciding where in this list it goes, which is why the list is written down.

`self.nodes` is id -> NodeData and is the single shared surface between all
eight. A mixin that grows its own parallel store is the bug this structure is
meant to avoid.
"""

import tkinter as tk
from tkinter import ttk

from .ui_mixin import VisualExplorerUIMixin
from .data_mixin import VisualExplorerDataMixin
from .layout_universe_mixin import VisualExplorerLayoutUniverseMixin
from .layout_sugiyama_mixin import VisualExplorerLayoutSugiyamaMixin
from .drawing_mixin import VisualExplorerDrawingMixin
from .interaction_mixin import VisualExplorerInteractionMixin
from .highlight_mixin import VisualExplorerHighlightMixin
from .persistence_mixin import VisualExplorerPersistenceMixin
from .context_menu_mixin import VisualExplorerContextMenuMixin

class VisualExplorerTab(ttk.Frame, 
                        VisualExplorerUIMixin, 
                        VisualExplorerDataMixin, 
                        VisualExplorerLayoutUniverseMixin,
                        VisualExplorerLayoutSugiyamaMixin,
                        VisualExplorerDrawingMixin,
                        VisualExplorerInteractionMixin,
                        VisualExplorerHighlightMixin,
                        VisualExplorerPersistenceMixin,
                        VisualExplorerContextMenuMixin):
    
    def __init__(self, notebook, root_app):
        super().__init__(notebook)
        self.notebook = notebook
        self.root_app = root_app 
        
        self.nodes = {} # id -> NodeData
        self.edges = [] # list of (from_id, to_id, type)
        self.file_nodes = {} # file_path -> node_id
        self.visible_nodes = set() # Set of node IDs to draw
        self.layout_reverse = False # Forward vs Backward layout
        
        self.offset_x = 0
        self.offset_y = 0
        self.scale = 1.0
        self.drag_data = {"x": 0, "y": 0, "item": None}
        self.pan_data = {"x": 0, "y": 0}
        
        # Defined Palettes for Hierarchy
        self.folder_palettes = [
            "#FF5733", "#33FF57", "#3357FF", "#FF33F6", "#33FFF6", 
            "#F6FF33", "#FF8C33", "#8C33FF", "#FF338C", "#33FF8C",
            "#D4AC0D", "#1ABC9C", "#9B59B6", "#E74C3C", "#2ECC71"
        ]
        self.folder_colors = {} # folder_path -> color

        self._setup_ui()
        self._setup_context_menu()
