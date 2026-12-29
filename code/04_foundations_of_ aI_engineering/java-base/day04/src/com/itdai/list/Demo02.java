package com.itdai.list;

import java.util.ArrayList;

public class Demo02 {
    public static void main(String[] args) {

        ArrayList<String> list1 = new ArrayList<>();
        list1.add("马哥"); //向集合中添加元素,在末尾添加元素
        list1.add("梅超风");
        list1.add("梅军建");
        list1.add("林青霞");
        list1.add("何锦涛");
        System.out.println(list1);

        list1.add(3,"刘亦菲"); //指定索引位置添加元素
        System.out.println(list1);
        list1.set(0,"马老板"); //将指定索引的元素,修改为新值
        System.out.println(list1);
        System.out.println(list1.get(5));//获取指定索引位置的元素
        System.out.println(list1.contains("梅超风"));//判断集合中是否包含元素,boolean
        System.out.println(list1.contains("梅爱己"));
        System.out.println(list1.size());//获取集合元素的个数
        list1.remove("林青霞");//删除集合中某个元素
        System.out.println(list1);
        list1.remove(1);//删除集合中指定索引对应的元素
        System.out.println(list1);
        list1.clear();//清空集合
        System.out.println(list1);

    }
}
