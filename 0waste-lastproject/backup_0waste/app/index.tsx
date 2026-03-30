import React, { useEffect, useState } from 'react';
import { View, Text, FlatList, Image, TouchableOpacity, SafeAreaView, StatusBar, ActivityIndicator } from 'react-native';
import { supabase } from '../src/lib/supabase';
import { Stack, useRouter } from 'expo-router';

interface Product {
  id: string;
  name: string;
  description: string;
  original_price: number;
  discount_price: number;
  image_url: string;
  status: string;
}

export default function HomeScreen() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    fetchProducts();
  }, []);

  async function fetchProducts() {
    try {
      const { data, error } = await supabase
        .from('products')
        .select('*')
        .order('created_at', { ascending: false });

      if (error) throw error;
      if (data) setProducts(data);
    } catch (error) {
      console.error('Error fetching products:', error);
    } finally {
      setLoading(false);
    }
  }

  const renderItem = ({ item }: { item: Product }) => (
    <TouchableOpacity 
      className="bg-white m-2 rounded-2xl shadow-sm overflow-hidden flex-1 border border-gray-100"
      onPress={() => router.push(`/product/${item.id}`)}
    >
      <Image 
        source={{ uri: item.image_url || 'https://via.placeholder.com/150' }} 
        className="w-full h-40 bg-gray-200"
        resizeMode="cover"
      />
      <View className="p-3">
        <Text className="text-gray-800 font-bold text-lg" numberOfLines={1}>{item.name}</Text>
        <Text className="text-gray-500 text-xs mb-2" numberOfLines={2}>{item.description}</Text>
        
        <View className="flex-row items-center gap-2">
          <Text className="text-red-400 line-through text-xs">Rp{item.original_price.toLocaleString()}</Text>
          <Text className="text-brand-dark font-extrabold text-base">Rp{item.discount_price.toLocaleString()}</Text>
        </View>
        
        <View className="mt-3 bg-brand-light/10 self-start px-2 py-1 rounded-full">
          <Text className="text-brand-dark text-[10px] font-bold">Hemat {( (1 - item.discount_price/item.original_price) * 100).toFixed(0)}%!</Text>
        </View>
      </View>
    </TouchableOpacity>
  );

  return (
    <SafeAreaView className="flex-1 bg-gray-50">
      <Stack.Screen options={{ title: '0waste Marketplace' }} />
      <StatusBar barStyle="light-content" />
      
      <View className="px-4 py-4">
        <Text className="text-2xl font-bold text-gray-900">Selamatkan Makanan 🍱</Text>
        <Text className="text-gray-500">Kualitas tinggi, harga teman.</Text>
      </View>

      {loading ? (
        <View className="flex-1 justify-center items-center">
          <ActivityIndicator size="large" color="#40407a" />
        </View>
      ) : (
        <FlatList
          data={products}
          renderItem={renderItem}
          keyExtractor={(item) => item.id}
          numColumns={2}
          contentContainerClassName="px-2"
          ListEmptyComponent={
            <View className="mt-20 items-center px-10">
              <Text className="text-4xl">🌱</Text>
              <Text className="text-gray-400 text-center mt-4 italic">Belum ada makanan tersedia di sekitarmu. Coba lagi nanti ya!</Text>
            </View>
          }
        />
      )}

      {/* Floating Action Button for AI Assistant */}
      <TouchableOpacity 
        className="absolute bottom-6 right-6 bg-brand-dark w-16 h-16 rounded-full items-center justify-center shadow-lg"
        onPress={() => router.push('/chat')}
      >
        <Text className="text-2xl">🤖</Text>
      </TouchableOpacity>
    </SafeAreaView>
  );
}
