package com.itdai.interface2;

public class Demo01 {
    public static void main(String[] args) {

        swimming(new Dog());
        swimming(new Frog());
        //swimming(new Cat());

    }

    //定义一个方法.用来接收任何会游泳的动物,让他们参加游泳比赛
    //将方法的参数定义为Swim接口, 可以接收该接口任何实现类对象(多态语法),以此提升方法的扩展性
    //如果某些类没有实现接口,不能调用该方法,起到数据的筛选作用
    public static void swimming(Swim s){//Swim s = new Dog()
        System.out.println("先热身");
        System.out.println("开始游泳~~");
        s.swim();
        System.out.println("游泳比赛结束");
    }


//    public static void swimming(Dog d){
//        System.out.println("先热身");
//        System.out.println("开始游泳~~");
//        d.swim();
//        System.out.println("游泳比赛结束");
//    }
//
//    public static void swimming(Frog f){
//        System.out.println("先热身");
//        System.out.println("开始游泳~~");
//        f.swim();
//        System.out.println("游泳比赛结束");
//    }
}
