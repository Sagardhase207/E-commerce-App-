import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useLocation, useNavigate } from 'react-router-dom';
import { fetchProducts, fetchCategories } from '../features/products/productSlice';
import ProductCard from '../components/ProductCard';
import { FaFilter, FaTimes, FaSearch, FaSort } from 'react-icons/fa';

const ProductsPage = () => {
  const dispatch = useDispatch();
  const location = useLocation();
  const navigate = useNavigate();
  const { products, categories, loading, totalPages, currentPage } = useSelector((state) => state.products);
  
  const [filters, setFilters] = useState({
    search: '',
    category: '',
    minPrice: '',
    maxPrice: '',
    sort: 'name',
    order: 'asc',
  });
  
  const [showFilters, setShowFilters] = useState(false);
  
  // Parse query parameters on component mount and when URL changes
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const newFilters = { ...filters };
    
    if (params.has('search')) newFilters.search = params.get('search');
    if (params.has('category')) newFilters.category = params.get('category');
    if (params.has('min_price')) newFilters.minPrice = params.get('min_price');
    if (params.has('max_price')) newFilters.maxPrice = params.get('max_price');
    if (params.has('sort')) newFilters.sort = params.get('sort');
    if (params.has('order')) newFilters.order = params.get('order');
    if (params.has('page')) newFilters.page = params.get('page');
    
    setFilters(newFilters);
    
    // Fetch products based on URL parameters
    dispatch(fetchProducts({
      search: params.get('search') || '',
      category: params.get('category') || '',
      min_price: params.get('min_price') || '',
      max_price: params.get('max_price') || '',
      ordering: params.has('sort') ? `${params.get('order') === 'desc' ? '-' : ''}${params.get('sort')}` : '',
      page: params.get('page') || 1,
    }));
  }, [dispatch, location.search]);
  
  useEffect(() => {
    dispatch(fetchCategories());
  }, [dispatch]);
  
  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    setFilters(prev => ({ ...prev, [name]: value }));
  };
  
  const handleSortChange = (e) => {
    const { value } = e.target;
    const [sort, order] = value.split('-');
    setFilters(prev => ({ ...prev, sort, order }));
  };
  
  const applyFilters = () => {
    const params = new URLSearchParams();
    
    if (filters.search) params.set('search', filters.search);
    if (filters.category) params.set('category', filters.category);
    if (filters.minPrice) params.set('min_price', filters.minPrice);
    if (filters.maxPrice) params.set('max_price', filters.maxPrice);
    if (filters.sort) params.set('sort', filters.sort);
    if (filters.order) params.set('order', filters.order);
    params.set('page', 1); // Reset to first page when filters change
    
    navigate(`/products?${params.toString()}`);
    setShowFilters(false);
  };
  
  const resetFilters = () => {
    setFilters({
      search: '',
      category: '',
      minPrice: '',
      maxPrice: '',
      sort: 'name',
      order: 'asc',
    });
    navigate('/products');
    setShowFilters(false);
  };
  
  const handlePageChange = (page) => {
    const params = new URLSearchParams(location.search);
    params.set('page', page);
    navigate(`/products?${params.toString()}`);
  };
  
  const handleSearch = (e) => {
    e.preventDefault();
    applyFilters();
  };
  
  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">Products</h1>
      
      {/* Search and Filter Bar */}
      <div className="flex flex-col md:flex-row justify-between items-center mb-6">
        <form onSubmit={handleSearch} className="w-full md:w-1/2 mb-4 md:mb-0">
          <div className="relative">
            <input
              type="text"
              placeholder="Search products..."
              className="w-full p-3 pl-10 border rounded-lg"
              name="search"
              value={filters.search}
              onChange={handleFilterChange}
            />
            <FaSearch className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
            <button 
              type="submit" 
              className="absolute right-3 top-1/2 transform -translate-y-1/2 bg-primary text-white p-1 rounded"
            >
              Search
            </button>
          </div>
        </form>
        
        <div className="flex space-x-4">
          <div className="relative">
            <select
              className="appearance-none bg-white border rounded-lg p-3 pr-10 cursor-pointer"
              value={`${filters.sort}-${filters.order}`}
              onChange={handleSortChange}
            >
              <option value="name-asc">Name (A-Z)</option>
              <option value="name-desc">Name (Z-A)</option>
              <option value="price-asc">Price (Low to High)</option>
              <option value="price-desc">Price (High to Low)</option>
              <option value="created_at-desc">Newest</option>
              <option value="created_at-asc">Oldest</option>
            </select>
            <FaSort className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
          </div>
          
          <button 
            onClick={() => setShowFilters(!showFilters)}
            className="bg-secondary text-white p-3 rounded-lg flex items-center"
          >
            <FaFilter className="mr-2" /> Filters
          </button>
        </div>
      </div>
      
      {/* Filter Panel */}
      {showFilters && (
        <div className="bg-gray-100 p-6 rounded-lg mb-6">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-xl font-bold">Filters</h3>
            <button 
              onClick={() => setShowFilters(false)}
              className="text-gray-500 hover:text-gray-700"
            >
              <FaTimes />
            </button>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block mb-2 font-medium">Category</label>
              <select
                name="category"
                value={filters.category}
                onChange={handleFilterChange}
                className="w-full p-2 border rounded"
              >
                <option value="">All Categories</option>
                {categories.map((category) => (
                  <option key={category.id} value={category.id}>
                    {category.name}
                  </option>
                ))}
              </select>
            </div>
            
            <div>
              <label className="block mb-2 font-medium">Min Price</label>
              <input
                type="number"
                name="minPrice"
                value={filters.minPrice}
                onChange={handleFilterChange}
                placeholder="Min Price"
                className="w-full p-2 border rounded"
                min="0"
              />
            </div>
            
            <div>
              <label className="block mb-2 font-medium">Max Price</label>
              <input
                type="number"
                name="maxPrice"
                value={filters.maxPrice}
                onChange={handleFilterChange}
                placeholder="Max Price"
                className="w-full p-2 border rounded"
                min="0"
              />
            </div>
          </div>
          
          <div className="flex justify-end mt-4 space-x-4">
            <button 
              onClick={resetFilters}
              className="px-4 py-2 border border-gray-300 rounded hover:bg-gray-100"
            >
              Reset
            </button>
            <button 
              onClick={applyFilters}
              className="px-4 py-2 bg-primary text-white rounded hover:bg-primary-dark"
            >
              Apply Filters
            </button>
          </div>
        </div>
      )}
      
      {/* Products Grid */}
      {loading ? (
        <div className="flex justify-center items-center h-64">
          <div className="loader"></div>
        </div>
      ) : products.length > 0 ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <h3 className="text-xl font-medium mb-2">No products found</h3>
          <p className="text-gray-600">Try adjusting your search or filter criteria</p>
        </div>
      )}
      
      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex justify-center mt-8">
          <nav className="flex items-center space-x-2">
            <button
              onClick={() => handlePageChange(currentPage - 1)}
              disabled={currentPage === 1}
              className={`px-3 py-1 rounded ${currentPage === 1 ? 'bg-gray-200 cursor-not-allowed' : 'bg-gray-200 hover:bg-gray-300'}`}
            >
              Previous
            </button>
            
            {[...Array(totalPages)].map((_, index) => {
              const page = index + 1;
              return (
                <button
                  key={page}
                  onClick={() => handlePageChange(page)}
                  className={`px-3 py-1 rounded ${currentPage === page ? 'bg-primary text-white' : 'bg-gray-200 hover:bg-gray-300'}`}
                >
                  {page}
                </button>
              );
            })}
            
            <button
              onClick={() => handlePageChange(currentPage + 1)}
              disabled={currentPage === totalPages}
              className={`px-3 py-1 rounded ${currentPage === totalPages ? 'bg-gray-200 cursor-not-allowed' : 'bg-gray-200 hover:bg-gray-300'}`}
            >
              Next
            </button>
          </nav>
        </div>
      )}
    </div>
  );
};

export default ProductsPage;