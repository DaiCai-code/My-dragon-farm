package com.itdai.poly2;

public class Demo01 {

    public static void main(String[] args) {

        makeJuice(new Apple());

        makeJuice(new Orange());

        makeJuice(new WaterMelan());

    }

    //多态的好处： 定义方法时，可以将方法的参数定义为父类的类型，可以接收任何子类的对象
    //           提升方法的扩展性

    // Fruit f = new Apple()     Fruit f = new Orange()   Fruit f = new WaterMelan()
    public static void makeJuice(Fruit f){
        System.out.println("开始榨果汁");
        f.getJuice();
        System.out.println("兑点水");
        System.out.println("放点糖精");
        System.out.println("一杯果汁做好了");
    }


//    public static void makeJuice(Apple a){  // Apple a = new Apple()
//        System.out.println("开始榨果汁");
//        a.getJuice();
//        System.out.println("兑点水");
//        System.out.println("放点糖精");
//        System.out.println("一杯果汁做好了");
//    }
//
//
//    public static void makeJuice(Orange o){  // Apple a = new Apple()
//        System.out.println("开始榨果汁");
//        o.getJuice();
//        System.out.println("兑点水");
//        System.out.println("放点糖精");
//        System.out.println("一杯果汁做好了");
//    }
}
