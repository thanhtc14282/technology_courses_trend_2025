import scrapy
import re
from scrapy_playwright.page import PageMethod
from urllib.parse import urljoin

class SpidertechcoursesSpider(scrapy.Spider):
    name = "spiderTechCourses"
    allowed_domains = ["www.udemy.com"]
    start_urls = ["https://www.udemy.com/courses/it-and-software/"]
  
    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(
                url,
                meta={
                    "playwright": True,
                    "playwright_page_methods": [
                        PageMethod("wait_for_load_state", "networkidle"),
                        PageMethod("evaluate", "window.scrollBy(0, 1200)"),
                        PageMethod("wait_for_timeout", 800),
                    ],
                },
                callback=self.parse,
            )

    async def parse(self, response):
        course_list = response.xpath('//div[contains(@class,"course-list_container")]')
        course = course_list.xpath('.//div[contains(@class,"course-list_card-layout-container")]')

        for course_info in course:
            title = course_info.xpath('.//h3/a//text()').get().strip()
            describe = course_info.xpath('.//p[contains(@class, "course-headline")]/text()').get()
            instructors = course_info.xpath('.//div[contains(@class, "course-card-instructors_instructor-list__helor")]')
            rating = course_info.xpath('.//span[contains(@class,"star-rating_rating-number")]/text()').get()
            student = course_info.xpath('.//span[contains(@class,"ud-text-xs course-card-ratings_reviews-text")]/text()').get().strip("()")
            totalhours = course_info.xpath('.//div[contains(@class, "course-card-details_row")]//span[1]/text()').get().replace("total hours","").strip()
            lectures = course_info.xpath('.//div[contains(@class, "course-card-details_row")]//span[2]/text()').get().replace("lectures", "").strip()
            level = course_info.xpath('.//div[contains(@class, "course-card-details_row")]//span[3]/text()').get()
            curprice = course_info.xpath('.//div[contains(@class,"course-card_price-text-base-price-text-component-discount-price")]//span[2]//text()').get()
            oriprice = course_info.xpath('.//div[@data-purpose="course-old-price-text"]//span[not(contains(@class, "ud-sr-only"))]//text()').get()
            status = course_info.xpath('.//div[contains(@class, "ribbon_ribbon")]//text()').get()
            link = 'https://www.udemy.com'+ course_info.xpath('.//h3/a/@href').get()

            yield {
                "title": title,
                "describe": describe,
                "instructors": instructors, 
                "rating": rating,
                "student": student,
                "totalhours": totalhours,
                "lectures": lectures,
                "level": level,
                "curprice": curprice,
                "oriprice": oriprice,
                "status": status,
                "link": link
            }

        btn_nextpage = response.xpath('//a[contains(@class,"pagination_next") and @aria-label="next page"]/@href').get()
        if btn_nextpage:
            next_url = urljoin(response.url, btn_nextpage)
            yield scrapy.Request(
                next_url,
                meta={
                    "playwright": True,
                    "playwright_page_methods": [
                        PageMethod("wait_for_load_state","networkidle"),
                        PageMethod("evaluate", "window.scrollBy(0, 1200)"),
                        PageMethod("wait_for_timeout", 800),
                    ],
                },
                callback=self.parse
            )             