package com.itdai.interface2;

public class Test {
    public static void main(String[] args) {
        Dog dog = new Dog();
        Frog frog = new Frog();

        swimming(dog);
        swimming(frog);

    }
    public static void swimming(Swim swim){
        //限制传入游泳接口的实现类对象
        swim.swim();
    }
}
