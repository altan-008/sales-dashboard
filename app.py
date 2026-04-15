
import pandas as pd 
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Sales Dashboard",page_icon=":bar_chart:",layout="wide")


@st.cache_data
def get_excel_data(file):

    df = pd.read_excel(
        io = file,
        engine= 'openpyxl',
    )

    # Replace original city names with Chennai, Coimbatore, and Madurai
    if "City" in df.columns:
        city_map = {
            "Yangon": "Chennai",
            "Naypyitaw": "Coimbatore",
            "Mandalay": "Madurai",
        }
        df["City"] = df["City"].replace(city_map)

    # Adding hour column to dataframe
    if "Time" in df.columns:
        df["Hour"] = pd.to_datetime(df["Time"],format="%H:%M:%S").dt.hour
    return df

# File uploader in sidebar
uploaded_file = st.sidebar.file_uploader(
    "📂 Upload Excel File", type=["xlsx"]
)

if uploaded_file:
    df = get_excel_data(uploaded_file)
    
    # Check if required columns exist
    required_columns = ["City", "Customer_type", "Gender", "Total", "Rating", "Product line", "Hour"]
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        st.error(f"❌ Missing required columns: {', '.join(missing_columns)}")
        st.info(f"📋 Available columns in your file: {', '.join(df.columns.tolist())}")
        st.stop()
    
    if st.sidebar.button("🔄 Refresh Data"):
        st.cache_data.clear()

    # side bar

    st.sidebar.header("Please filter here")
    city = st.sidebar.multiselect(
        "select the city:",
        options=df["City"].unique(),
        default=df["City"].unique()

    )

    customer_type = st.sidebar.multiselect(
        "select customer type:",
        options=df["Customer_type"].unique(),
        default=df["Customer_type"].unique()

    )

    gender = st.sidebar.multiselect(
        "select the gender:",
        options=df["Gender"].unique(),
        default=df["Gender"].unique()

    )

    # filter functionality
    df_selection = df.query(
        "City == @city & Customer_type == @customer_type & Gender == @gender"
    )

    st.dataframe(df_selection)

    # main page

    st.title("Sales Dashboard")
    st.markdown("##")

    #top kpi's

    total_sales = int(df_selection["Total"].sum())
    average_rating = round(df_selection["Rating"].mean(),1)
    star_rating = ":star:" * int(round(average_rating,0))
    average_sales_by_transaction = round(df_selection["Total"].mean(),2)

    # adding the vaiable in three column in dashboard

    left_column, middle_column,right_column = st.columns(3)

    with left_column:
        st.subheader("Total Sales:")
        st.subheader(f"₹ {total_sales}")

    with middle_column:
        st.subheader("Average Rating:")
        st.subheader(f"{average_rating} {star_rating}")

    with right_column:
        st.subheader("Average sales by transaction")
        st.subheader(f"₹ {average_sales_by_transaction}")

    st.markdown("---")

    # sales by product line barchart
    sales_by_productline = df_selection.groupby(by=["Product line"])[["Total"]].sum().sort_values(by="Total")

    fig_product_sales = px.bar(
        sales_by_productline,
        x="Total",
        y=sales_by_productline.index,
        orientation="h",
        title="<b> Sales by product line</b>",
        color_discrete_sequence=["#0083B8"] * len(sales_by_productline),
        template="plotly_white",
    )

    fig_product_sales.update_layout(
        plot_bgcolor ="rgba(0,0,0,0)",
        xaxis = (dict(showgrid=False))

    )

    # Sales by hour

    sales_by_hour = df_selection.groupby(by=["Hour"])[["Total"]].sum().sort_values(by="Total")


    fig_product_sales_by_hour = px.bar(
        sales_by_hour,
        x=sales_by_hour.index,
        y="Total",
        title="<b> Sales by hour</b>",
        color_discrete_sequence=["#0083B8"] * len(sales_by_hour),
        template="plotly_white",
    )

    fig_product_sales_by_hour.update_layout(
        xaxis = (dict(tickmode="linear")),
        plot_bgcolor ="rgba(0,0,0,0)",
        yaxis = (dict(showgrid=False))

    )

    # adding two graph to two columns.

    left_column,right_column = st.columns(2)
    left_column.plotly_chart(fig_product_sales,use_container_width = True)
    right_column.plotly_chart(fig_product_sales_by_hour,use_container_width = True)

    # hide streamlit style
    hide_st_style = """
                    <style>
                    #Mainmenu {visibility:hidden;}
                    footer {visibility:hidden;}
                    header {visibility:hidden;}
                    </style>

    """
    st.markdown(hide_st_style,unsafe_allow_html=True)

else:
    st.info("👆 Upload an Excel file to get started")
    st.stop()