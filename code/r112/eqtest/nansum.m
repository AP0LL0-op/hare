function y = nansum(x)
y = sum(x(~isnan(x)));
end
