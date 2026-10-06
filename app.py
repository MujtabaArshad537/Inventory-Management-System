import streamlit as st
import mysql.connector as mysql
import pandas as pd

# 1. Page Configuration
st.set_page_config(
    page_title="Enterprise Inventory Management System",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. Corporate Light Theme Custom Styling
st.markdown("""
    <style>
        .main { 
            background-color: #f8fafc; 
        }
        .stButton>button {
            background-color: #ffffff; 
            color: #1e293b; 
            border: 1px solid #cbd5e1;
            border-radius: 6px; 
            padding: 6px 18px; 
            font-weight: 500; 
            transition: all 0.2s ease;
        }
        .stButton>button:hover { 
            border-color: #3b82f6; 
            color: #3b82f6; 
            background-color: #eff6ff; 
        }
        div[data-testid="stMetricValue"] { 
            font-size: 28px; 
            font-weight: 700; 
            color: #0f172a; 
        }
        .stTextInput>div>div>input, .stSelectbox>div>div>div {
            border-radius: 6px;
        }
    </style>
""", unsafe_allow_html=True)

# 3. Relational Database Connection Instance
def get_db_connection():
    return mysql.connect(
        host="localhost",
        user="root",
        password="your password",  # <-- Update with your local MySQL password
        database="Enterprise_IMS",
        autocommit=True
    )

# 4. Standard Grid Renderer Data Component
def display_data_table(query, params=None):
    try:
        conn = get_db_connection()
        df = pd.read_sql(query, conn, params=params)
        conn.close()
        if not df.empty:
            df.columns = [col.replace('_', ' ').title() for col in df.columns]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No records found matching the current criteria.")
    except Exception as e:
        st.error(f"Database Connection Error: Verification of local MySQL service required. Details: {e}")

if "active_sql_string" not in st.session_state:
    st.session_state.active_sql_string = "-- System Status: Idle. Awaiting user transaction interface commands."

def run_database_action(query_string, success_msg, data_tuple=None):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(query_string, data_tuple if data_tuple else ())
        conn.commit()
        cursor.close()
        conn.close()
        st.session_state.active_sql_string = query_string
        st.toast(success_msg)
        return True
    except Exception as e:
        st.error(f"Database Transaction Error: Operation aborted. Details: {e}")
        return False

# 6. Primary System Header Banner
st.markdown("""
    <div style="background-color:#ffffff; padding:20px 25px; border-radius:10px; margin-bottom:25px; border:1px solid #e2e8f0; box-shadow: 0 1px 3px rgba(0,0,0,0.02)">
        <h1 style="color:#0f172a; margin:0; font-family:-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; font-size:24px; font-weight:700;">Enterprise Inventory Control Panel</h1>
        <p style="color:#64748b; margin:6px 0 0 0; font-size:13px; font-weight:500;">
            Project Development Group: Mujtaba, Ahsaan, Bilal, & Mushaid &bull; Connection Status: Active
        </p>
    </div>
""", unsafe_allow_html=True)

# 7. Layout Structural Partitioning
main_workspace, side_inspector = st.columns([0.72, 0.28])

with side_inspector:
    st.markdown("### SQL Statement Monitor")
    st.caption("Real-time observation of atomic queries transmitted to the database engine:")
    st.code(st.session_state.active_sql_string, language="sql")
    
    st.markdown("---")
    st.markdown("### Inventory System Metrics")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*), SUM(quantity_in_stock), AVG(price) FROM products")
        stats = cursor.fetchone()
        cursor.close()
        conn.close()
        st.metric(label="Total Unique Products", value=stats[0] if stats[0] else 0)
        st.metric(label="Total Stock on Hand", value=int(stats[1]) if stats[1] else 0)
        st.metric(label="Average Product Valuation", value=f"${float(stats[2]):.2f}" if stats[2] else "$0.00")
    except:
        st.caption("Awaiting schema records initialization check loops.")

with main_workspace:
    # Interface Relational System Tabs Navigation Mapping
    tab_dashboard, tab_products, tab_warehouses, tab_categories, tab_suppliers, tab_sales = st.tabs([
        "Main Dashboard", "Manage Products", "Manage Warehouses", "Manage Categories", "Manage Suppliers", "New Sale Invoice"
    ])
    
    
    with tab_dashboard:
        st.markdown("### Unified Inventory Ledger Overview")
        st.caption("Consolidated matrix combining products, categories, suppliers, and locations via relational inner join queries.")
        
        search_col, filter_col = st.columns([2, 1])
        with search_col:
            user_search = st.text_input("Search Records", placeholder="Filter criteria by product name...")
        with filter_col:
            try:
                categories_data = pd.read_sql("SELECT category_name FROM categories", get_db_connection())
            except:
                categories_data = pd.DataFrame()
            options_list = ["All Categories"] + list(categories_data["category_name"].unique()) if not categories_data.empty else ["All Categories"]
            selected_category = st.selectbox("Categorical Group Filter", options_list)
            
        join_query = """
            SELECT p.product_id, p.product_name, c.category_name, s.supplier_name, w.warehouse_name, w.city, p.price, p.quantity_in_stock 
            FROM products p
            INNER JOIN categories c ON p.category_id = c.category_id
            INNER JOIN suppliers s ON p.supplier_id = s.supplier_id
            INNER JOIN warehouses w ON p.warehouse_id = w.warehouse_id
        """
        conditions = []
        arguments = []
        if user_search:
            conditions.append("p.product_name LIKE %s")
            arguments.append(f"%{user_search}%")
        if selected_category != "All Categories":
            conditions.append("c.category_name = %s")
            arguments.append(selected_category)
            
        if conditions:
            join_query += " WHERE " + " AND ".join(conditions)
            
        display_data_table(join_query, tuple(arguments) if arguments else None)

    # --------------------------------------------------------------------------------------------
    # TAB 2: PRODUCTS CRUD operations
    # --------------------------------------------------------------------------------------------
    with tab_products:
        st.markdown("### Product Catalog Configuration Registry")
        display_data_table("SELECT * FROM products")
        
        col_add, col_edit, col_del = st.columns(3)
        with col_add:
            with st.expander("Register New Product Line", expanded=False):
                try:
                    c_list = pd.read_sql("SELECT category_id, category_name FROM categories", get_db_connection())
                    s_list = pd.read_sql("SELECT supplier_id, supplier_name FROM suppliers", get_db_connection())
                    w_list = pd.read_sql("SELECT warehouse_id, warehouse_name FROM warehouses", get_db_connection())
                    
                    if not (c_list.empty or s_list.empty or w_list.empty):
                        with st.form("add_product_form"):
                            p_name = st.text_input("Product Identifier Label")
                            p_cat = st.selectbox("Assign Category Group (FK)", list(c_list["category_name"]))
                            p_sup = st.selectbox("Assign Supplier Profile (FK)", list(s_list["supplier_name"]))
                            p_wh = st.selectbox("Assign Warehouse Location (FK)", list(w_list["warehouse_name"]))
                            p_price = st.number_input("Unit Price Base Valuation ($)", min_value=0.01, value=10.00)
                            p_stock = st.number_input("Initial Warehouse Units Inventory Count", min_value=0, value=100)
                            
                            if st.form_submit_button("Commit Product Entry Row"):
                                cat_id = int(c_list[c_list["category_name"] == p_cat]["category_id"].values[0])
                                sup_id = int(s_list[s_list["supplier_name"] == p_sup]["supplier_id"].values[0])
                                wh_id = int(w_list[w_list["warehouse_name"] == p_wh]["warehouse_id"].values[0])
                                
                                q = "INSERT INTO products (product_name, category_id, supplier_id, warehouse_id, price, quantity_in_stock) VALUES (%s, %s, %s, %s, %s, %s)"
                                if run_database_action(q, "Product profile record written successfully.", (p_name, cat_id, sup_id, wh_id, p_price, p_stock)):
                                    st.rerun()
                    else:
                        st.warning("Pre-requisite Warning: Operational structural fields require data rows inside parent maps.")
                except:
                    st.caption("Awaiting initial table schemas creation configurations.")
                    
        with col_edit:
            with st.expander("Modify Product Pricing & Stock Metrics", expanded=False):
                try:
                    all_prods = pd.read_sql("SELECT product_id, product_name FROM products", get_db_connection())
                    if not all_prods.empty:
                        with st.form("edit_product_form"):
                            target_prod = st.selectbox("Target Product Selection Line", list(all_prods["product_name"]))
                            new_price = st.number_input("Revised Unit Price ($)", min_value=0.01, value=15.00)
                            new_stock = st.number_input("Revised Stock Quantity on Hand", min_value=0, value=150)
                            
                            if st.form_submit_button("Commit Parameters Upgrades"):
                                prod_id = int(all_prods[all_prods["product_name"] == target_prod]["product_id"].values[0])
                                q = "UPDATE products SET price = %s, quantity_in_stock = %s WHERE product_id = %s"
                                if run_database_action(q, "Product parameters altered successfully.", (new_price, new_stock, prod_id)):
                                    st.rerun()
                    else:
                        st.info("Product relation grid indices are empty.")
                except:
                    pass
                    
        with col_del:
            with st.expander("Remove Product Record Entry", expanded=False):
                try:
                    del_prods = pd.read_sql("SELECT product_id, product_name FROM products", get_db_connection())
                    if not del_prods.empty:
                        with st.form("delete_product_form"):
                            target_del_prod = st.selectbox("Target Record Selection Line", list(del_prods["product_name"]))
                            st.warning("Deletion Advisory: Permanent drop operations cannot be undone.")
                            if st.form_submit_button("Confirm Permanent Record Purge"):
                                prod_id = int(del_prods[del_prods["product_name"] == target_del_prod]["product_id"].values[0])
                                q = "DELETE FROM products WHERE product_id = %s"
                                if run_database_action(q, "Product structural row removed.", (prod_id,)):
                                    st.rerun()
                    else:
                        st.info("No records match structural delete inputs.")
                except:
                    pass

    # --------------------------------------------------------------------------------------------
    # TAB 3: WAREHOUSES CRUD operations
    # --------------------------------------------------------------------------------------------
    with tab_warehouses:
        st.markdown("### Warehouse Facility Management Registry")
        display_data_table("SELECT * FROM warehouses")
        
        w_add, w_edit, w_del = st.columns(3)
        with w_add:
            with st.expander("Establish New Warehouse Node", expanded=False):
                with st.form("add_warehouse_form"):
                    w_name = st.text_input("Warehouse Label Identifier")
                    w_city = st.text_input("Operational Regional City Location")
                    if st.form_submit_button("Commit Node Configuration"):
                        q = "INSERT INTO warehouses (warehouse_name, city) VALUES (%s, %s)"
                        if run_database_action(q, "Warehouse facility structure written.", (w_name, w_city)):
                            st.rerun()
                            
        with w_edit:
            with st.expander("Modify Hub Localization Attributes", expanded=False):
                try:
                    wh_list = pd.read_sql("SELECT warehouse_id, warehouse_name FROM warehouses", get_db_connection())
                    if not wh_list.empty:
                        with st.form("edit_warehouse_form"):
                            target_wh = st.selectbox("Target Warehouse Hub Node", list(wh_list["warehouse_name"]))
                            new_city = st.text_input("Revised Municipal Allocation Sector")
                            if st.form_submit_button("Commit Structural Mutation Changes"):
                                wh_id = int(wh_list[wh_list["warehouse_name"] == target_wh]["warehouse_id"].values[0])
                                q = "UPDATE warehouses SET city = %s WHERE warehouse_id = %s"
                                if run_database_action(q, "Warehouse profile localization parameters updated.", (new_city, wh_id)):
                                    st.rerun()
                except:
                    pass
                    
        with w_del:
            with st.expander("Decommission Facility Hub Node", expanded=False):
                try:
                    wh_del_list = pd.read_sql("SELECT warehouse_id, warehouse_name FROM warehouses", get_db_connection())
                    if not wh_del_list.empty:
                        with st.form("delete_warehouse_form"):
                            target_del_wh = st.selectbox("Target Facility Selection Element", list(wh_del_list["warehouse_name"]))
                            st.error("Cascade Constraint Warning: Execution will clear downstream relational child dependencies.")
                            if st.form_submit_button("Confirm Structural Hub Deletion"):
                                wh_id = int(wh_del_list[wh_del_list["warehouse_name"] == target_del_wh]["warehouse_id"].values[0])
                                q = "DELETE FROM warehouses WHERE warehouse_id = %s"
                                if run_database_action(q, "Warehouse operational facility node removed.", (wh_id,)):
                                    st.rerun()
                except:
                    pass

    # --------------------------------------------------------------------------------------------
    # TAB 4: CATEGORIES CRUD operations
    # --------------------------------------------------------------------------------------------
    with tab_categories:
        st.markdown("### Inventory Categorical Classification Index")
        display_data_table("SELECT * FROM categories")
        
        cat_add, cat_edit, cat_del = st.columns(3)
        with cat_add:
            with st.expander("Establish Asset Classification Category", expanded=False):
                with st.form("add_category_form"):
                    cat_name_input = st.text_input("Category Designation Label (Unique)")
                    cat_aisle_input = st.text_input("Physical Storage Building Aisle Matrix Assignment")
                    if st.form_submit_button("Commit Classification Matrix Row"):
                        q = "INSERT INTO categories (category_name, location_aisle) VALUES (%s, %s)"
                        if run_database_action(q, "Item classification category index stored.", (cat_name_input, cat_aisle_input)):
                            st.rerun()
                            
        with cat_edit:
            with st.expander("Modify Category Layout Assignment Pointer", expanded=False):
                try:
                    cats_edit_list = pd.read_sql("SELECT category_id, category_name FROM categories", get_db_connection())
                    if not cats_edit_list.empty:
                        with st.form("edit_category_form"):
                            target_cat = st.selectbox("Target Classification Struct Profile", list(cats_edit_list["category_name"]))
                            new_aisle = st.text_input("Revised Spatial Storage Aisle Vector Assignment")
                            if st.form_submit_button("Commit Layout Location Updates"):
                                cat_id = int(cats_edit_list[cats_edit_list["category_name"] == target_cat]["category_id"].values[0])
                                q = "UPDATE categories SET location_aisle = %s WHERE category_id = %s"
                                if run_database_action(q, "Classification layout mapping adjusted.", (new_aisle, cat_id)):
                                    st.rerun()
                except:
                    pass
                    
        with cat_del:
            with st.expander("Wipe Structural Category Reference Group", expanded=False):
                try:
                    cats_del_list = pd.read_sql("SELECT category_id, category_name FROM categories", get_db_connection())
                    if not cats_del_list.empty:
                        with st.form("delete_category_form"):
                            target_del_cat = st.selectbox("Target Group Selection Index", list(cats_del_list["category_name"]))
                            st.error("Cascade Execution Threat Warning: Drops cross-referenced child rows in downstream tables.")
                            if st.form_submit_button("Confirm Category Index Structural Drop"):
                                cat_id = int(cats_del_list[cats_del_list["category_name"] == target_del_cat]["category_id"].values[0])
                                q = "DELETE FROM categories WHERE category_id = %s"
                                if run_database_action(q, "Category structural link removed from schema bounds.", (cat_id,)):
                                    st.rerun()
                except:
                    pass

    # --------------------------------------------------------------------------------------------
    # TAB 5: SUPPLIERS CRUD operations
    # --------------------------------------------------------------------------------------------
    with tab_suppliers:
        st.markdown("### Manufacturing Supplier Contract Directory")
        display_data_table("SELECT * FROM suppliers")
        
        s_add, s_edit, s_del = st.columns(3)
        with s_add:
            with st.expander("Onboard Logistics Manufacturing Vendor Account", expanded=False):
                with st.form("add_supplier_form"):
                    sup_name_input = st.text_input("Corporate Corporate Legal Identity Name")
                    sup_email_input = st.text_input("Communications Gateway Email Address")
                    sup_status_input = st.selectbox("Initial Account Authorization State", ["Active", "Suspended"])
                    if st.form_submit_button("Commit Supplier Operational Profile"):~
                        q = "INSERT INTO suppliers (supplier_name, contact_email, status) VALUES (%s, %s, %s)"
                        if run_database_action(q, "Supply entity validation index committed.", (sup_name_input, sup_email_input, sup_status_input)):
                            st.rerun()
                            
        with s_edit:
            with st.expander("Modify Vendor Contract Operational Metrics", expanded=False):
                try:
                    sups_edit_list = pd.read_sql("SELECT supplier_id, supplier_name FROM suppliers", get_db_connection())
                    if not sups_edit_list.empty:
                        with st.form("edit_supplier_form"):
                            target_sup = st.selectbox("Target Supplier Business Account Profile", list(sups_edit_list["supplier_name"]))
                            new_email = st.text_input("Revised Communication Interface Address")
                            new_status = st.selectbox("Revised Governance Operational Access Flag", ["Active", "Suspended"])
                            if st.form_submit_button("Commit Profile Contract Parameter Changes"):
                                sup_id = int(sups_edit_list[sups_edit_list["supplier_name"] == target_sup]["supplier_id"].values[0])
                                q = "UPDATE suppliers SET contact_email = %s, status = %s WHERE supplier_id = %s"
                                if run_database_action(q, "Supplier configuration row matrix records updated.", (new_email, new_status, sup_id)):
                                    st.rerun()
                except:
                    pass
                    
        with s_del:
            with st.expander("Terminate Supplier Contract Interface Row", expanded=False):
                try:
                    sups_del_list = pd.read_sql("SELECT supplier_id, supplier_name FROM suppliers", get_db_connection())
                    if not sups_del_list.empty:
                        with st.form("delete_supplier_form"):
                            target_del_sup = st.selectbox("Target Supplier Enterprise Element Selection", list(sups_del_list["supplier_name"]))
                            st.error("Severe Integrity Drop Notice: Erasing records clears cross-referenced product nodes.")
                            if st.form_submit_button("Confirm Permanent Vendor Revocation"):
                                sup_id = int(sups_del_list[sups_del_list["supplier_name"] == target_del_sup]["supplier_id"].values[0])
                                q = "DELETE FROM suppliers WHERE supplier_id = %s"
                                if run_database_action(q, "Supplier node completely purged from schema configuration logs.", (sup_id,)):
                                    st.rerun()
                except:
                    pass

  # --------------------------------------------------------------------------------------------
    # TAB 6: SALES TERMINAL AND AUDIT LOGS (MODIFIED WITH INVENTORY VALIDATION LOGIC)
    # --------------------------------------------------------------------------------------------
    with tab_sales:
        st.markdown("### Transactional Invoicing Desk (ACID Point of Sale System)")
        st.write("Submitting sales documentation activates explicit database-level triggers to deduct stock counts instantly.")
        
        input_form_side, master_invoice_side = st.columns([1, 1])
        with input_form_side:
            try:
                active_inventory = pd.read_sql("SELECT product_id, product_name, price, quantity_in_stock FROM products", get_db_connection())
                if not active_inventory.empty:
                    # Added row['quantity_in_stock'] to the map tuple for local verification
                    sales_dropdown_map = {f"{row['product_name']} (Stock: {row['quantity_in_stock']}, Unit Price: ${row['price']})": (row['product_id'], row['price'], row['quantity_in_stock']) for _, row in active_inventory.iterrows()}
                    with st.form("checkout_terminal_form", clear_on_submit=True):
                        customer_name_input = st.text_input("Customer Client Entity Designation Profile", value="External Client Corp")
                        selected_sale_item = st.selectbox("Target Product Stock Asset Line to Dispatch", list(sales_dropdown_map.keys()))
                        item_quantity_input = st.number_input("Purchase Allotment Ordered Unit Count Quantity", min_value=1, value=1)
                        
                        if st.form_submit_button("Execute Multi-Stage Transaction Commit Stack"):
                            product_id_val, product_price_val, current_stock_val = sales_dropdown_map[selected_sale_item]
                            
                            # ---- NEW INVENTORY CHECK LOGIC ----
                            if item_quantity_input > current_stock_val:
                                st.error(f"Transaction Aborted: Insufficient stock. Requested: {item_quantity_input} units, Available: {current_stock_val} units.")
                            else:
                                try:
                                    # Sequential atomic execution routine running database transaction
                                    conn = get_db_connection()
                                    cursor = conn.cursor()
                                    cursor.execute("INSERT INTO orders (customer_name) VALUES (%s)", (customer_name_input,))
                                    last_order_id = cursor.lastrowid
                                    cursor.execute("INSERT INTO order_items (order_id, product_id, quantity_ordered, unit_price) VALUES (%s, %s, %s, %s)", 
                                                   (last_order_id, product_id_val, item_quantity_input, product_price_val))
                                    conn.commit()
                                    cursor.close()
                                    conn.close()
                                    
                                    st.session_state.active_sql_string = f"-- EXPLICIT MULTI-STAGE ACID TRANSACTION ROUTINE COMPLETED:\nINSERT INTO orders (customer_name) VALUES ('{customer_name_input}');\nINSERT INTO order_items (order_id, product_id, quantity_ordered, unit_price) VALUES ({last_order_id}, {product_id_val}, {item_quantity_input}, {product_price_val});\n\n-- SERVER AUTO ACTION ACTIONS FIRED VIA TRIGGERS:\n-- 1. stock deducted on products relation via trigger after_order_item_insert \n-- 2. change history log tuple generated inside audit trail matrix via trigger after_product_update_log."
                                    st.toast("Transaction processed. Background triggers updated stock profiles successfully.")
                                    st.rerun()
                                except Exception as db_err:
                                    st.error(f"Database Integrity Violation: Transaction rejected by server rules. Details: {db_err}")
                else:
                    st.info("Product catalog parameters are empty.")
            except:
                pass
                
        with master_invoice_side:
            st.markdown("#### System Master Invoices")
            display_data_table("SELECT * FROM orders ORDER BY order_id DESC")
            
        st.markdown("---")
        st.markdown("### System Audit Trail (Automated Background Database Logs)")
        st.write("This log table updates via database server triggers (`after_product_update_log`). No application logic writes to this table—it is entirely managed by the database engine.")
        display_data_table("SELECT * FROM inventory_logs ORDER BY log_id DESC")