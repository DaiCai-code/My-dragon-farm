package com.itdai.extendsdemo.demo3;

public class Phone {
    private String brand;
    private double price;


    public void call() {
        System.out.println("打电话");
    }

    public String getBrand() {
        return brand;
    }

    public void setBrand(String brand) {
        this.brand = brand;
    }

    public double getPrice() {
        return price;
    }

    public void setPrice(double price) {
        this.price = price;
    }
}
