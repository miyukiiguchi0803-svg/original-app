"use client";
import Image from "next/image";
import { useState, useEffect, useMemo } from "react";
interface OutfitItem {
  product_id: string;
  name: string;
  brand: string;
  price: number;
  image_path: string;
  product_url: string;
  reason: string;
}

interface OutfitRecommendation {
  outfit_name: string;
  items: OutfitItem[];
  reason: string;
  total_price: number;
  remaining_budget: number;
}
export default function Home() {
  const [season, setSeason] = useState("");
  const [occasion, setOccasion] = useState("");
  const [budget, setBudget] = useState("");
  const [style, setStyle] = useState("");


const [recommendation, setRecommendation] =
  useState<OutfitRecommendation | null>(null);
const [loading, setLoading] = useState(false);
const [error, setError] = useState("");
const [personImage, setPersonImage] = useState<File | null>(null);
const [tryOnImage, setTryOnImage] = useState("");
const [tryOnLoading, setTryOnLoading] = useState(false);
const [tryOnError, setTryOnError] = useState("");

const personImageUrl = useMemo(() => {
    if (!personImage) return "";
  
    return URL.createObjectURL(personImage);
  }, [personImage]);
  
  useEffect(() => {
    return () => {
      if (personImageUrl) {
        URL.revokeObjectURL(personImageUrl);
      }
    };
  }, [personImageUrl]);

const handleRecommend = async () => {
  setLoading(true);
  setError("");
  setRecommendation(null);

  try {
    const response = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL}/api/recommend/`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          budget: Number(budget),
          user_conditions: `季節：${season}、シーン：${occasion}、希望スタイル：${style}`,
        }),
      }
    );

    if (!response.ok) {
      throw new Error("AI推薦に失敗しました。");
    }

    const data = await response.json();
    setRecommendation(data);

  } catch (err) {
    setError(
      err instanceof Error
        ? err.message
        : "予期しないエラーが発生しました。"
    );
  } finally {
    setLoading(false);
  }
};

const handleTryOn = async () => {
  if (!personImage) {
    setTryOnError("人物画像をアップロードしてください。");
    return;
  }

  if (!recommendation || recommendation.items.length === 0) {
    setTryOnError("先にコーディネートを提案してもらってください。");
    return;
  }

  setTryOnLoading(true);
  setTryOnError("");
  setTryOnImage("");

  try {
    // AIが推薦した全商品を取得
    const productIds = recommendation.items.map(
      (item) => item.product_id
    );

    const formData = new FormData();
    formData.append("person_image", personImage);
    formData.append("product_ids", JSON.stringify(productIds));

    const response = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL}/api/try-on/`,
      {
        method: "POST",
        body: formData,
      }
    );

    const data = await response.json();

    if (!response.ok) {
      console.error("Django API Error:", data);
      throw new Error(
        data.error || data.detail || `試着画像の生成に失敗しました (${response.status})`
      );
    }

    setTryOnImage(data.image);

  } catch (err) {
    setTryOnError(
      err instanceof Error
        ? err.message
        : "予期しないエラーが発生しました。"
    );
  } finally {
    setTryOnLoading(false);
  }
};


  return (
    <main className="min-h-screen bg-[#F8F7F4] text-[#292824]">
      {/* Header */}
      <header className="flex items-center justify-between px-8 py-6 md:px-16">
        <h1 className="text-2xl font-semibold tracking-widest">
          STYLE AI
        </h1>

        <nav className="hidden gap-8 text-sm md:flex">
          <a href="#recommend">コーデを探す</a>
          <a href="#about">ABOUT</a>
        </nav>
      </header>

      {/* Hero */}
      <section className="mx-auto max-w-5xl px-8 py-24 text-center md:py-32">
        <p className="mb-6 text-xs tracking-[0.35em] text-[#9A8874]">
          YOUR PERSONAL AI STYLIST
        </p>

        <h2 className="text-4xl font-light leading-relaxed md:text-6xl">
          今日のあなたに、
          <br />
          ぴったりのコーデを。
        </h2>

        <p className="mx-auto mt-8 max-w-2xl text-sm leading-8 text-[#77736D]">
          季節、シーン、予算、あなたの好みに合わせて、
          AIが実際に購入できるアイテムから
        <span className="whitespace-nowrap">
          コーディネートを提案します。
        </span>
        </p>

        <a
          href="#recommend"
          className="mt-12 inline-block bg-[#292824] px-10 py-4 text-sm tracking-widest text-white transition hover:bg-[#625B50]"
        >
          コーディネートを探す
        </a>
      </section>

      {/* Recommendation */}
      
{/* Recommendation */}
<section
  id="recommend"
  className="mx-auto max-w-3xl px-8 pb-32"
>
  <div className="border-t border-[#DDD9D1] pt-12 text-center">
    <p className="text-xs tracking-[0.3em] text-[#9A8874]">
      AI COORDINATE
    </p>

    <h3 className="mt-5 text-2xl font-medium">
      あなたの希望を教えてください
    </h3>

    <p className="mt-4 text-sm text-[#77736D]">
      シーンや予算に合わせて、AIがコーディネートを提案します。
    </p>
  </div>

  <form className="mt-12 space-y-8">

    {/* Season */}
    <div>
      <label className="mb-3 block text-sm font-medium">
        01. 季節
      </label>
      <select
        value={season}
        onChange={(e) => setSeason(e.target.value)}
        className="w-full border border-[#DDD9D1] bg-white p-4 text-sm"
      >
      <option value="">季節を選択してください</option>
      <option value="spring">春</option>
      <option value="summer">夏</option>
      <option value="autumn">秋</option>
      <option value="winter">冬</option>
      </select>
    </div>

    {/* Occasion */}
    <div>
      <label className="mb-3 block text-sm font-medium">
        02. 着用シーン（TPO）
      </label>
      <select
        value={occasion}
        onChange={(e) => setOccasion(e.target.value)}
        className="w-full border border-[#DDD9D1] bg-white p-4 text-sm"
      >
      <option value="">シーンを選択してください</option>
      <option value="office">オフィス</option>
      <option value="date">デート</option>
      <option value="casual">休日のお出かけ</option>
      <option value="wedding_afterparty">結婚式二次会</option>
    </select>
    </div>

    {/* Budget */}
    <div>
      <label className="mb-3 block text-sm font-medium">
        03. 予算（円）
      </label>
      <input
        type="number"
        value={budget}
        onChange={(e) => setBudget(e.target.value)}
        placeholder="例：20000"
        min="1"
        className="w-full border border-[#DDD9D1] bg-white p-4 text-sm"
      />
    </div>

    {/* Style */}
    <div>
      <label className="mb-3 block text-sm font-medium">
        04. 希望するスタイル
      </label>
      <select
        value={style}
        onChange={(e) => setStyle(e.target.value)}
        className="w-full border border-[#DDD9D1] bg-white p-4 text-sm"
      >
      <option value="">スタイルを選択してください</option>
      <option value="elegant">きれいめ・上品</option>
      <option value="casual">カジュアル</option>
      <option value="feminine">フェミニン</option>
      <option value="simple">シンプル</option>
      </select>
    </div>
    {/* Personal Photo */}
<div>
  <label className="mb-3 block text-sm font-medium">
    05. 試着に使用する写真
  </label>

  <div className="border border-dashed border-[#BDB5A8] bg-white p-8 text-center">
    <input
      type="file"
      accept="image/jpeg,image/png,image/webp"
      onChange={(e) =>
        setPersonImage(e.target.files?.[0] ?? null)
      }
      className="w-full text-sm"
    />

    <p className="mt-3 text-xs text-[#77736D]">
      JPEG・PNG・WebP形式に対応
    </p>

    {personImage && personImageUrl && (
      <div className="mt-6">
        <p className="mb-3 text-sm">
          選択中：{personImage.name}
        </p>

        <div className="mx-auto max-w-xs overflow-hidden">
          <img
            src={personImageUrl}
            alt="試着に使用する写真"
            className="h-auto w-full object-contain"
          />
          <button
            type="button"
            onClick={() => {
            setPersonImage(null);
          }}
          className="mt-3 text-sm text-[#77736D] underline"
          >
          写真を削除する
          </button>
        </div>
      </div>
    )}
  </div>

  
</div>


    
<button
  type="button"
  onClick={handleRecommend}
  disabled={loading}
  className="w-full bg-[#292824] py-5 text-sm tracking-widest text-white transition hover:bg-[#625B50] disabled:opacity-50"
>
  {loading
    ? "AIがコーディネートを考えています..."
    : "AIにコーディネートを提案してもらう"}
</button>


  </form>

{/* Error Message */}
{error && (
  <div className="mt-6 rounded border border-red-200 bg-red-50 p-4 text-sm text-red-700">
    {error}
  </div>
)}

{/* AI Recommendation Result */}
{recommendation && (
  <div className="mt-16 border-t border-[#DDD9D1] pt-12">

    <p className="text-xs tracking-[0.3em] text-[#9A8874]">
      YOUR AI COORDINATE
    </p>

    <h3 className="mt-5 text-3xl font-medium">
      {recommendation.outfit_name}
    </h3>

    <p className="mt-5 text-sm leading-8 text-[#77736D]">
      {recommendation.reason}
    </p>

    {/* 商品一覧 */}
    <div className="mt-10 space-y-5">
      
{recommendation.items.map((item) => (
  <div
    key={item.product_id}
    className="border border-[#DDD9D1] bg-white p-6"
  >
    {/* 商品画像 */}
    <div className="mb-5 aspect-[3/4] overflow-hidden bg-[#F5F3EF]">
      <img
        src={`${process.env.NEXT_PUBLIC_API_URL}/media/${item.image_path}`}
        alt={item.name}
        className="h-full w-full object-contain"
      />
    </div>

    {/* ブランド */}
    <p className="text-xs text-[#9A8874]">
      {item.brand}
    </p>

    {/* 商品名 */}
    <h4 className="mt-2 text-lg font-medium">
      {item.name}
    </h4>

    {/* 価格 */}
    <p className="mt-3 text-sm">
      ¥{item.price.toLocaleString("ja-JP")}
    </p>

    {/* おすすめ理由 */}
    <p className="mt-3 text-sm leading-7 text-[#77736D]">
      {item.reason}
    </p>

    {/* 商品ページへのリンク */}
    {item.product_url && (
      <a
        href={item.product_url}
        target="_blank"
        rel="noopener noreferrer"
        className="mt-5 inline-block border-b border-[#9A8874] pb-1 text-sm text-[#806B54] hover:opacity-60"
      >
        商品ページを見る ↗
      </a>
    )}
  </div>
))}
</div>


    {/* 試着ボタン */}
    <div className="mt-8">
      <button
        onClick={handleTryOn}
        disabled={tryOnLoading || !personImage}
        className="w-full rounded-full bg-stone-800 px-6 py-4 text-white transition hover:bg-stone-700 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {tryOnLoading
          ? "試着画像を生成しています..."
          : "このコーデを試着する"}
      </button>

      {tryOnError && (
        <p className="mt-3 text-sm text-red-600">
          {tryOnError}
        </p>
      )}
      {tryOnImage && (
        <div className="mt-10">
        <p className="mb-5 text-xs tracking-[0.3em] text-[#9A8874]">
          YOUR VIRTUAL TRY-ON
        </p>

        <img
          src={tryOnImage}
          alt="バーチャル試着結果"
          className="mx-auto w-full max-w-md border border-[#DDD9D1]"
        />
      </div>
    )}
    </div>

    {/* 合計金額 */}
    <div className="mt-8 bg-[#EEEAE2] p-6">
      <div className="flex justify-between text-sm">
        <span>合計金額</span>
        <span className="font-semibold">
          ¥{recommendation.total_price.toLocaleString("ja-JP")}
        </span>
      </div>

      <div className="mt-3 flex justify-between text-sm">
        <span>残り予算</span>
        <span>
          ¥{recommendation.remaining_budget.toLocaleString("ja-JP")}
        </span>
      </div>
    </div>

  </div>
)}

</section>


      {/* Footer */}
      <footer className="border-t border-[#DDD9D1] py-8 text-center text-xs tracking-widest text-[#99948B]">
        © STYLE AI
      </footer>
    </main>
  );
}
