import streamlit as st
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from dotenv import load_dotenv
import os
import pandas as pd

load_dotenv()

ua = UserAgent()
BASE_URL = os.getenv("BASE_URL")
URL = os.getenv("URL")
HEADERS = {
    "User-Agent": ua.random,
}


def fetch_data(url):
    response = requests.get(url, headers=HEADERS)
    if response.status_code == 200:
        return response.text

    return None


def extract_book_detail(book_data):
    data = {}

    title = book_data.select("h3 a")[0].get_text()
    image = book_data.select(".image_container img")[0]
    image_url = f"{BASE_URL}{image['src'].split('../')[-1]}"
    rating = book_data.select(".star-rating")[0]["class"][-1]
    price = book_data.select(".product_price p.price_color")[0].get_text()
    link = book_data.select(".image_container a")[0]["href"]
    full_link = f"{BASE_URL}catalogue/{link}"

    data["title"] = title
    data["image"] = image_url
    data["rating"] = rating
    data["price"] = price[1:]
    data["link"] = full_link

    return data


def extract_books(raw_data):
    soup = BeautifulSoup(raw_data, "html.parser")
    book_containers = soup.select("article.product_pod")

    links = []
    for book in book_containers:
        link = book.select(".image_container a")[0]["href"]
        links.append(f"{BASE_URL}catalogue/{link}")

    books = []
    for link in links:
        res = fetch_data(link)

        data = {}
        if res:
            soup = BeautifulSoup(res, "html.parser")
            article = soup.find(class_="product_page")

            title = article.select(".product_main h1")[0].get_text()
            image = article.select(".thumbnail img")[0]["src"]
            price = article.find(class_="price_color").get_text()[1:]
            desc = article.find(id="product_description").find_next_sibling("p").text

            data["title"] = title
            data["image"] = f"{BASE_URL}/{image.split('../')[-1]}"
            data["desc"] = desc[:140] + "..." if len(desc) > 140 else desc
            data["price"] = price
            data["link"] = link

        books.append(data)
        # break

    return books


def card(data):
    with st.container(border=True):
        col1, col2 = st.columns([1, 3], vertical_alignment="center", gap="medium")
        with col1:
            st.image(data["image"], width='stretch')
        with col2:
            st.subheader(f"{data['title']}")
            st.write(f'{data["desc"]}')
            st.write(f'##### {data["price"]}')
            st.link_button("Product page", data["link"], help="Go to the actual product page")
            st.space(size=5)


def render_data(data):
    for book in data:
        card(book)


def main():
    st.title("ScrapPractice: Streamlit Scraping Playground")
    st.markdown("**Ethical scraping demos - Deployed on Streamlit - GitHub-ready practice app**")
    st.divider()
    with st.spinner("Fetching and cleaning data..."):
        data = fetch_data(URL)
        extracted_books = extract_books(data)

    if extracted_books:
        st.header("Data Preview - Card")
        render_data(extracted_books)

        st.header("Data Preview - CSV")
        df = pd.DataFrame(extracted_books)
        st.dataframe(df, hide_index=True)

        st.header("Data Preview - JSON")
        st.json(extracted_books)


if __name__ == "__main__":
    main()
