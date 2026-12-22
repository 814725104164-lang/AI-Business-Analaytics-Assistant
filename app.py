import gradio as gr
import pandas as pd
import matplotlib.pyplot as plt
import tempfile

df = None


# Upload Dataset
def upload_dataset(file):
    global df

    if file is None:
        return "Please upload a CSV file.", None, None, None, None

    try:
        # Read uploaded CSV
        df = pd.read_csv(file)
        df.columns = df.columns.str.strip()

        required = ["Product", "Sales", "Profit", "Category"]

        if not all(col in df.columns for col in required):
            df = None
            return "Required columns are missing.", None, None, None, None

        df["Sales"] = pd.to_numeric(df["Sales"], errors="raise")
        df["Profit"] = pd.to_numeric(df["Profit"], errors="raise")

        # Business calculations
        revenue = df["Sales"].sum()
        profit = df["Profit"].sum()

        sales = df.groupby("Product")["Sales"].sum()
        profits = df.groupby("Product")["Profit"].sum()
        categories = df.groupby("Category")["Sales"].sum()

        best_product = sales.idxmax()
        low_product = sales.idxmin()
        best_category = categories.idxmax()

        # Sales Graph
        fig1, ax1 = plt.subplots()
        sales.plot(kind="bar", ax=ax1)
        ax1.set_title("Product-wise Sales Analysis")
        ax1.set_ylabel("Sales (Rs.)")
        plt.tight_layout()

        # Profit Graph
        fig2, ax2 = plt.subplots()
        profits.plot(kind="bar", ax=ax2)
        ax2.set_title("Product-wise Profit Analysis")
        ax2.set_ylabel("Profit (Rs.)")
        plt.tight_layout()

        # Category Graph
        fig3, ax3 = plt.subplots()
        categories.plot(kind="pie", autopct="%1.1f%%", ax=ax3)
        ax3.set_title("Category-wise Sales Distribution")
        ax3.set_ylabel("")
        plt.tight_layout()

        # Generate report
        report = f"""
========================================
       BUSINESS ANALYTICS REPORT
========================================

TOTAL REVENUE: Rs. {revenue}
TOTAL PROFIT: Rs. {profit}

BEST SELLING PRODUCT: {best_product}
LOWEST SELLING PRODUCT: {low_product}

BEST PERFORMING CATEGORY: {best_category}

PRODUCT-WISE SALES
{sales.to_string()}

PRODUCT-WISE PROFIT
{profits.to_string()}

CATEGORY-WISE SALES
{categories.to_string()}

========================================
"""

        temp = tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".txt",
            delete=False,
            encoding="utf-8"
        )

        temp.write(report)
        temp.close()

        return (
            "Dataset uploaded and report generated successfully!",
            fig1,
            fig2,
            fig3,
            temp.name
        )

    except Exception as e:
        df = None
        return "Error: " + str(e), None, None, None, None


# Chatbot
def chatbot(message, history):
    global df

    if df is None:
        return "Please upload your CSV dataset first."

    question = message.lower().strip()

    revenue = df["Sales"].sum()
    profit = df["Profit"].sum()
    sales = df.groupby("Product")["Sales"].sum()

    if "revenue" in question:
        return f"Total Revenue: Rs. {revenue}"

    elif "margin" in question:
        if revenue == 0:
            return "Profit margin cannot be calculated."
        margin = (profit / revenue) * 100
        return f"Profit Margin: {margin:.2f}%"

    elif "profit" in question:
        return f"Total Profit: Rs. {profit}"

    elif any(x in question for x in [
        "best product", "highest selling",
        "product sells the most"
    ]):
        return f"Best Selling Product: {sales.idxmax()}"

    elif any(x in question for x in [
        "lowest", "least selling"
    ]):
        return f"Lowest Selling Product: {sales.idxmin()} (Rs. {sales.min()})"

    elif "category" in question:
        category = df.groupby("Category")["Sales"].sum()
        return f"Best Category: {category.idxmax()}"

    elif "quantity" in question:
        if "Quantity" in df.columns:
            return f"Total Quantity: {df['Quantity'].sum()}"
        return "Quantity column is not available."

    return "Please ask a business-related question."


# Gradio Application
with gr.Blocks() as demo:

    gr.Markdown("# AI Business Analytics Assistant")

    gr.Markdown(
        "Upload your business dataset, view graphs, "
        "ask questions and download reports."
    )

    file = gr.File(
        label="Upload Business CSV",
        file_types=[".csv"],
        type="filepath"
    )

    status = gr.Textbox(label="Dataset Status")

    sales_plot = gr.Plot(label="Sales Analysis")
    profit_plot = gr.Plot(label="Profit Analysis")
    category_plot = gr.Plot(label="Category Analysis")

    report_file = gr.File(label="Download Business Report")

    file.upload(
        upload_dataset,
        inputs=file,
        outputs=[
            status,
            sales_plot,
            profit_plot,
            category_plot,
            report_file
        ]
    )

    gr.ChatInterface(
        fn=chatbot,
        title="Business Analytics Chatbot",
        description="Ask questions about your business dataset."
    )


if __name__ == "__main__":
    demo.launch()
