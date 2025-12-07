from selenium import webdriver

driver = webdriver.Chrome()
driver.get('https://www.flipkart.com/samsung-galaxy-s24-fe-5g-graphite-128-gb/p/itme960199e26f23?pid=MOBH4ZG33EBNZKS7&lid=LSTMOBH4ZG33EBNZKS751CITE&marketplace=FLIPKART&store=tyy%2F4io&srno=b_1_1&otracker=CLP_BannerX3&fm=organic&iid=f16b790d-6dd2-4b8a-9df0-5f7050846d47.MOBH4ZG33EBNZKS7.SEARCH&ppt=clp&ppn=mobile-phones-store&ssid=x3dgg6biq80000001753788473386')
product_titles = driver.find_elements_by_class_name("Samsung Galaxy S24 FE 5G (Graphite, 128 GB) Reviews")
for title in product_titles:
    print(title.text)
driver.quit()
   