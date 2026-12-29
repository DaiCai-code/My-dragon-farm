package com.itdai.oop.demo1;

public class Phone {
    String brand;
    int price;
    String color;

    public void call(String number) {
        System.out.println("Calling " + number + " with " + brand);
    }
    public void sendMessage(String message) {
        System.out.println("Sending message: " + message + " with " + brand);
    }

    public void intro() {
        System.out.println("Phone brand: " + brand + ", price: " + price + ", color: " + color);
    }
}
