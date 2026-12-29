package com.itdai.interface2;

public class Frog extends Animal implements Swim{

    public Frog() {
    }
    public Frog(String breed, String color) {
        super(breed, color);
    }

    @Override
    public void swim(){
        System.out.println("蛙泳");
    }
}
