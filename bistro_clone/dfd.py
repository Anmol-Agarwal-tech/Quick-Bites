"""
Clean DFD Level 0, 1, 2 for Quick Bites – no overlapping.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

# Helper: rounded box
def draw_box(ax, x, y, w, h, text, color='lightblue', edge='black', fontsize=10, bold=True):
    box = FancyBboxPatch((x, y), w, h,
                         boxstyle=patches.BoxStyle("Round,pad=0.3"),
                         facecolor=color, edgecolor=edge, linewidth=1.5)
    ax.add_patch(box)
    weight = 'bold' if bold else 'normal'
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=fontsize, weight=weight)

# Helper: arrow with optional label inside a white background
def draw_arrow(ax, x1, y1, x2, y2, label='', style='->', dashed=False, label_offset=(0, 0.1)):
    arrow = FancyArrowPatch((x1, y1), (x2, y2),
                            arrowstyle=style,
                            linestyle='dashed' if dashed else 'solid',
                            linewidth=1.5,
                            color='black')
    ax.add_patch(arrow)
    if label:
        mx = (x1 + x2) / 2 + label_offset[0]
        my = (y1 + y2) / 2 + label_offset[1]
        # white background for label
        t = ax.text(mx, my, label, ha='center', va='center', fontsize=8,
                    bbox=dict(boxstyle="round,pad=0.2", facecolor='white', edgecolor='none'))
        t.set_bbox(dict(boxstyle="round,pad=0.2", facecolor='white', edgecolor='none'))

# -------------------------------------------------------------
# DFD Level 0
def draw_dfd_level0():
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis('off')

    # System
    draw_box(ax, 4.5, 3, 3, 1.5, 'QUICK BITES\nSYSTEM', color='white', fontsize=12)

    # External entities
    draw_box(ax, 0.8, 3, 2, 1.2, 'CUSTOMER', color='lightblue')
    draw_box(ax, 9.2, 4.5, 2, 1.2, 'SELLER', color='lightgreen')
    draw_box(ax, 9.2, 1.5, 2, 1.2, 'ADMIN', color='lightyellow')
    draw_box(ax, 9.2, -0.5, 2, 1.0, 'DELIVERY\nPERSON', color='lightgray', edge='gray')

    # Flows
    draw_arrow(ax, 2.8, 3.6, 4.4, 3.6, 'Login, Cart, Payment, Chat')
    draw_arrow(ax, 7.5, 3.6, 6.6, 3.6, 'Menu, Order Confirm, History', style='<-')
    draw_arrow(ax, 9.2, 5.1, 7.5, 4.2, 'Food Items, Status Update')
    draw_arrow(ax, 7.5, 2.4, 9.2, 2.0, 'Incoming Orders, Menu List')
    draw_arrow(ax, 9.2, 2.0, 7.5, 2.4, 'View Users/Orders', style='<-')
    draw_arrow(ax, 7.5, 2.7, 9.2, 0.5, 'User/Order Records')
    draw_arrow(ax, 7.5, 2.7, 9.2, -0.2, 'Delivery Assign', dashed=True)

    plt.title('DFD Level 0 – Context Diagram', fontsize=14)
    plt.tight_layout()
    plt.savefig('dfd_level0_fixed.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ dfd_level0_fixed.png")

# -------------------------------------------------------------
# DFD Level 1
def draw_dfd_level1():
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis('off')

    # Processes
    draw_box(ax, 1, 7, 2.2, 1.2, '1.0\nManage Menu\n(Seller)', color='#e6f3ff')
    draw_box(ax, 4, 7, 2.2, 1.2, '2.0\nProcess Order\n(Customer)', color='#e6f3ff')
    draw_box(ax, 7, 7, 2.2, 1.2, '5.0\nChatbot', color='#e6f3ff')
    draw_box(ax, 1, 3.5, 2.2, 1.2, '4.0\nManage Users\n(Admin)', color='#e6f3ff')
    draw_box(ax, 4, 3.5, 2.2, 1.2, '3.0\nHandle Payment', color='#e6f3ff')

    # Data stores
    draw_box(ax, 9, 2, 2, 1.0, 'D1\nUser DB', color='#f9f0d1')
    draw_box(ax, 11.5, 2, 2, 1.0, 'D2\nMenu DB', color='#f9f0d1')
    draw_box(ax, 9, 0.5, 2, 1.0, 'D3\nOrder DB', color='#f9f0d1')

    # External entities
    draw_box(ax, 4, 9.2, 2, 1.0, 'CUSTOMER', color='lightblue')
    draw_box(ax, 1, 9.2, 2, 1.0, 'SELLER', color='lightgreen')
    draw_box(ax, 7, 9.2, 2, 1.0, 'ADMIN', color='lightyellow')

    # Flows from external to processes
    draw_arrow(ax, 5, 9.2, 5, 8.2, 'order request')
    draw_arrow(ax, 5, 7.7, 5, 8.3, 'order confirm', style='<-')
    draw_arrow(ax, 2, 9.2, 2, 8.2, 'menu updates')
    draw_arrow(ax, 8, 9.2, 8, 8.2, 'manage request')
    draw_arrow(ax, 8, 7.7, 8, 8.3, 'lists', style='<-')

    # Process to data store arrows
    draw_arrow(ax, 2.1, 6.8, 10, 2.5, 'read/write')
    draw_arrow(ax, 5.1, 6.8, 9.5, 1.0, 'write cart/order')
    draw_arrow(ax, 5.1, 6.8, 12.5, 2.5, 'read menu')
    draw_arrow(ax, 5.1, 4.7, 9.5, 1.0, 'payment status')
    draw_arrow(ax, 2.1, 4.7, 9.5, 2.5, 'read users/orders')
    draw_arrow(ax, 8.1, 6.8, 9.5, 1.0, 'order status')

    plt.title('DFD Level 1 – Top Level Decomposition', fontsize=14)
    plt.tight_layout()
    plt.savefig('dfd_level1_fixed.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ dfd_level1_fixed.png")

# -------------------------------------------------------------
# DFD Level 2
def draw_dfd_level2():
    fig, ax = plt.subplots(figsize=(14, 9))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 9)
    ax.axis('off')

    # Sub-processes
    draw_box(ax, 0.5, 4, 1.8, 1.0, '2.1\nAdd to Cart', color='#e6ffe6')
    draw_box(ax, 2.8, 4, 1.8, 1.0, '2.2\nUpdate Cart', color='#e6ffe6')
    draw_box(ax, 5.1, 4, 1.8, 1.0, '2.3\nCheckout', color='#e6ffe6')
    draw_box(ax, 7.4, 4, 1.8, 1.0, '2.4\nCreate Order', color='#e6ffe6')
    draw_box(ax, 9.7, 1.5, 1.8, 1.2, '2.5\nUpdate\nOrder Status', color='#e6ffe6')

    # Data stores
    draw_box(ax, 2, 1.5, 1.5, 1.0, 'D2\nMenu DB', color='#f9f0d1')
    draw_box(ax, 5.5, 1.5, 1.5, 1.0, 'D3\nOrder DB', color='#f9f0d1')

    # External entities
    draw_box(ax, 0.5, 6.2, 1.8, 1.0, 'CUSTOMER', color='lightblue')
    draw_box(ax, 9.7, 6.2, 1.8, 1.0, 'SELLER', color='lightgreen')

    # Customer to sub-processes
    draw_arrow(ax, 1.4, 6.2, 1.4, 5.0, 'select item')
    draw_arrow(ax, 3.7, 6.2, 3.7, 5.0, 'change qty/remove')
    draw_arrow(ax, 6.0, 6.2, 6.0, 5.0, 'address, payment')

    # Internal arrows between sub-processes
    draw_arrow(ax, 2.3, 4.5, 2.8, 4.5)
    draw_arrow(ax, 4.6, 4.5, 5.1, 4.5)
    draw_arrow(ax, 6.9, 4.5, 7.4, 4.5)
    draw_arrow(ax, 7.4, 3.8, 8.6, 2.5, 'order data', dashed=True)

    # To data stores
    draw_arrow(ax, 1.4, 3.8, 2.3, 2.0, 'check exists')
    draw_arrow(ax, 1.4, 3.8, 5.8, 2.0, 'add to cart')
    draw_arrow(ax, 3.7, 3.8, 5.8, 2.0, 'update cart')
    draw_arrow(ax, 6.0, 3.8, 2.3, 2.0, 'read prices')
    draw_arrow(ax, 8.3, 3.8, 5.8, 2.0, 'create order,\nclear cart')
    draw_arrow(ax, 10.6, 2.2, 5.8, 2.0, 'update status')

    # Seller to update status
    draw_arrow(ax, 10.6, 6.2, 10.6, 2.7, 'new status')

    # Order confirmation back to customer
    draw_arrow(ax, 8.3, 4.0, 1.4, 5.2, 'order confirm,\n10-min estimate', style='<-', dashed=True)

    plt.title('DFD Level 2 – Process Order Decomposition', fontsize=14)
    plt.tight_layout()
    plt.savefig('dfd_level2_fixed.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("✅ dfd_level2_fixed.png")

# -------------------------------------------------------------
if __name__ == '__main__':
    print("Generating clean DFD images (fixed overlapping)...")
    draw_dfd_level0()
    draw_dfd_level1()
    draw_dfd_level2()
    print("\nAll images saved as dfd_level*_fixed.png")