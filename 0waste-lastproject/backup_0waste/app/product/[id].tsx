import React, { useEffect, useState } from 'react';
import { View, Text, Image, ScrollView, TouchableOpacity, SafeAreaView, ActivityIndicator, Alert } from 'react-native';
import { useLocalSearchParams, Stack, useRouter } from 'expo-router';
import { supabase } from '../../src/lib/supabase';

interface Product {
  id: string;
  name: string;
  description: string;
  original_price: number;
  discount_price: number;
  image_url: string;
  quantity: number;
  is_halal: boolean;
  status: string;
}

export default function ProductDetailScreen() {
  const { id } = useLocalSearchParams();
  const [product, setProduct] = useState<Product | null>(null);
  const [loading, setLoading] = useState(true);
  const [booking, setBooking] = useState(false);
  const router = useRouter();

  useEffect(() => {
    if (id) fetchProduct();
  }, [id]);

  async function fetchProduct() {
    try {
      const { data, error } = await supabase
        .from('products')
        .select('*')
        .eq('id', id)
        .single();

      if (error) throw error;
      setProduct(data);
    } catch (error) {
      console.error('Error fetching product:', error);
    } finally {
      setLoading(false);
    }
  }

  async function handleBooking(method: 'pickup' | 'delivery') {
    if (!product) return;
    setBooking(true);
    
    // Simulate booking flow
    setTimeout(() => {
      setBooking(false);
      Alert.alert(
        "Pemesanan Berhasil! 🎉",
        `Terima kasih telah menyelamatkan ${product.name}. Silakan lanjutkan ke lokasi untuk ${method === 'pickup' ? 'diambil' : 'pengantaran'}.`,
        [{ text: "OK", onPress: () => router.replace('/') }]
      );
    }, 1500);
  }

  if (loading) return (
    <View className="flex-1 justify-center items-center bg-white">
      <ActivityIndicator size="large" color="#40407a" />
    </View>
  );

  if (!product) return (
    <View className="flex-1 justify-center items-center bg-white">
      <Text className="text-gray-500">Produk tidak ditemukan.</Text>
    </View>
  );

  return (
    <SafeAreaView className="flex-1 bg-white">
      <Stack.Screen options={{ title: product.name }} />
      <ScrollView>
        <Image 
          source={{ uri: product.image_url || 'https://via.placeholder.com/400' }} 
          className="w-full h-80 bg-gray-200"
        />
        
        <View className="p-6">
          <View className="flex-row justify-between items-start mb-4">
            <View className="flex-1">
              <Text className="text-2xl font-bold text-gray-900">{product.name}</Text>
              {product.is_halal && (
                <View className="bg-green-100 self-start px-2 py-0.5 rounded-md mt-1">
                  <Text className="text-green-700 text-[10px] font-bold">HALAL ✅</Text>
                </View>
              )}
            </View>
            <View className="items-end">
              <Text className="text-brand-dark text-2xl font-black">Rp{product.discount_price.toLocaleString()}</Text>
              <Text className="text-gray-400 line-through text-sm">Rp{product.original_price.toLocaleString()}</Text>
            </View>
          </View>

          <View className="bg-gray-50 p-4 rounded-2xl mb-6">
            <Text className="text-gray-700 leading-6">{product.description}</Text>
          </View>

          <View className="mb-8">
            <Text className="text-gray-900 font-bold mb-2">Pilih Metode:</Text>
            <View className="flex-row gap-3">
              <TouchableOpacity 
                onPress={() => handleBooking('pickup')}
                disabled={booking}
                className="flex-1 bg-white border-2 border-brand-dark p-4 rounded-2xl items-center"
              >
                <Text className="text-2xl mb-1">🏪</Text>
                <Text className="text-brand-dark font-bold">Pick-Up</Text>
              </TouchableOpacity>
              
              <TouchableOpacity 
                onPress={() => handleBooking('delivery')}
                disabled={booking}
                className="flex-1 bg-brand-dark p-4 rounded-2xl items-center"
              >
                <Text className="text-2xl mb-1">🛵</Text>
                <Text className="text-white font-bold">Delivery</Text>
              </TouchableOpacity>
            </View>
          </View>
        </View>
      </ScrollView>

      {booking && (
        <View className="absolute inset-0 bg-white/80 justify-center items-center">
          <ActivityIndicator size="large" color="#40407a" />
          <Text className="mt-4 font-bold text-brand-dark">Memproses pesanan...</Text>
        </View>
      )}
    </SafeAreaView>
  );
}
