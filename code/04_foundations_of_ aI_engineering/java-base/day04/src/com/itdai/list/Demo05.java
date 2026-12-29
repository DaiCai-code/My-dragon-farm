package com.itdai.list;

import java.util.ArrayList;
import java.util.Iterator;

public class Demo05 {
    public static void main(String[] args) {

        ArrayList<String> list = new ArrayList<>();
        list.add("Java入门");
        list.add("宁夏枸杞");
        list.add("黑枸杞");
        list.add("人字拖");
        list.add("特级枸杞");
        list.add("枸杞子");
        System.out.println(list);
        //将带枸杞的商品，从集合中移除

        //增强for循环，底层使用迭代器实现遍历：所以不能使用增强for遍历，使用集合对象删除
        for(String goods:list){
            if(goods.contains("枸杞")){
                list.remove(goods);
            }
        }
        System.out.println(list);

    }

    //使用迭代器遍历：如果使用迭代器遍历，要使用迭代器的remove删除元素
    //如果使用迭代器遍历，使用集合对象删除，出现并发修改异常
    private static void delete3(ArrayList<String> list) {
        //如果使用迭代器遍历集合， 使用集合对象删除元素，出现并发修改异常：ConcurrentModificationException
        Iterator<String> it = list.iterator();
        while(it.hasNext()){
            String goods = it.next();
            if(goods.contains("枸杞")){
                //list.remove(goods);
                it.remove(); //使用迭代器的方法删除集合元素
            }
        }
        System.out.println(list);
    }

    //使用普通for循环遍历， 从最后一个元素开始判断，避免遗漏元素
    private static void delete2(ArrayList<String> list) {
        for(int i = list.size()-1; i >= 0; i--){
            String goods = list.get(i);
            if(goods.contains("枸杞")){
                list.remove(goods);
            }
        }
        System.out.println(list);
    }

    //使用普通for循环遍历， 获取元素之后，判断是否包含枸杞，如果包含删除该元素
    //从0索引开始获取，删除某个元素之后，后面的元素索引会往前挪，所以删除元素之后，需要让索引--，避免出现元素判断遗漏
    private static void delete1(ArrayList<String> list) {
        for(int i = 0; i <= list.size()-1; i++){
            String goods = list.get(i);
            if(goods.contains("枸杞")){
                list.remove(goods);
                i--;
            }
        }
        System.out.println(list);
    }
}
