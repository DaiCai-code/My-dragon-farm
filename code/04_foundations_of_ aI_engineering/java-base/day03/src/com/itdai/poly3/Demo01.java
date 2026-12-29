package com.itdai.poly3;

public class Demo01 {
    public static void main(String[] args) {

        sports(new Student());
        sports(new Teacher());
    }
    //该方法，可以接收任何会跑步的人对象
    //多态的弊端:  父类中没有的方法,使用多态接收子类对象后, 该方法不能使用
    //向上转型: 使用父类的类型引用/变量 接收 子类的对象
    //向下转型: 将父类的类型引用/变量  转型为  子类的类型引用/变量
    //        事项: 使用强制转换    Student s = (Student)person;
    //instanceof： 判断左边的变量 存储的是否是右边的类型对象，如果是：结果为true. 如果不是：结果为false
    //ClassCastException: 类型转换异常  将A类的对象,转型为B类的类型(A 和 B 没有子父类的关系)
    public static void sports(Person person){// Person person = new Teacher();

        System.out.println("跑步比赛开始，大家听从发令枪~");
        System.out.println("预备 -- 崩~~~");
        person.run();
        //在向下转型时,先验证该变量中存储的是否是Student类的对象,如果是再转型
        //如果该变量中存储的不是Student类的对象,直接转换,则会抛出ClassCastException
        if(person instanceof Student){
            Student stu = (Student)person;
            stu.playGame();
        }
        System.out.println("跑步比赛结束，大家休息以下~");
    }

}
